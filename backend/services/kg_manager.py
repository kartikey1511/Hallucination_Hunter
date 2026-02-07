import os
from neo4j import GraphDatabase
from dotenv import load_dotenv
from backend.services.embedding_service import EmbeddingService

load_dotenv()

class KGManager:
    def __init__(self):
        uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        username = os.getenv("NEO4J_USERNAME", "neo4j")
        password = os.getenv("NEO4J_PASSWORD", "password")
        self.driver = GraphDatabase.driver(uri, auth=(username, password))
        self.embedding_service = EmbeddingService()

    def close(self):
        self.driver.close()

    def run_query(self, query, parameters=None):
        with self.driver.session() as session:
            result = session.run(query, parameters)
            return [record.data() for record in result]

    def add_triple(self, subject, relation, object_node, confidence=1.0, source=None):
        """
        Adds a triple to the graph. 
        Subject and Object are merged as nodes. 
        Relation is created as a directed edge.
        """
        query = """
        MERGE (s:Entity {name: $sub})
        MERGE (o:Entity {name: $obj})
        MERGE (s)-[r:RELATION {type: $rel}]->(o)
        SET r.confidence = $conf, r.source = $src
        RETURN s, r, o
        """
        params = {
            "sub": subject, 
            "obj": object_node, 
            "rel": relation, 
            "conf": confidence, 
            "src": source
        }
        result = self.run_query(query, params)
        
        # Also store embeddings in ChromaDB
        self.embedding_service.add_entity(subject, "subject")
        self.embedding_service.add_entity(object_node, "object")
        
        return result

    def verify_claim(self, subject, relation, object_node):
        """
        Robust verification.
        1. Tries exact match first.
        2. If failed, fetches all neighbors of the Subject (fuzzy matched)
           to allow the application layer to find semantic matches.
        """
        # 1. Exact Match
        query_exact = """
        MATCH (s:Entity {name: $sub})-[r:RELATION {type: $rel}]->(o:Entity {name: $obj})
        RETURN s, r, o
        """
        exact_res = self.run_query(query_exact, {"sub": subject, "obj": object_node, "rel": relation})
        if exact_res:
            return exact_res

        # 2. Embedding-based Entity Linking
        # Find similar entities in vector space
        similar_entities = self.embedding_service.find_similar_entities(subject, top_k=5)
        
        all_facts = []
        if similar_entities:
            # Gather facts from ALL significantly similar entities
            for match in similar_entities:
                # distance is cosine distance (1 - similarity if using 'cosine' in ChromaDB)
                # For ChromaDB 'cosine' space, distance = 1.0 - similarity
                # A distance of 0.6 means 0.4 similarity - much more lenient.
                if match['distance'] > 0.6: 
                    continue
                    
                # Bidirectional search: find all facts where this entity is either subject or object
                query_neighbors = """
                MATCH (e1:Entity {name: $ent})-[r:RELATION]-(e2:Entity)
                RETURN e1.name as subject, r.type as relation, e2.name as object
                """
                facts = self.run_query(query_neighbors, {"ent": match['name']})
                all_facts.extend(facts)
        
        return all_facts

    def get_all_nodes(self):
        return self.run_query("MATCH (n) RETURN n.name LIMIT 50")

    def get_all_triples(self, limit=100):
        """
        Returns all triples in the graph as a list of dictionaries.
        """
        query = """
        MATCH (s:Entity)-[r:RELATION]->(o:Entity)
        RETURN s.name as subject, r.type as relation, o.name as object, 
               r.confidence as confidence, r.source as source
        LIMIT $limit
        """
        return self.run_query(query, {"limit": limit})

    def delete_triple(self, subject, relation, object_node):
        """
        Deletes a specific triple from the graph.
        """
        query = """
        MATCH (s:Entity {name: $sub})-[r:RELATION {type: $rel}]->(o:Entity {name: $obj})
        DELETE r
        RETURN count(r) as deleted
        """
        result = self.run_query(query, {"sub": subject, "rel": relation, "obj": object_node})
        return result

    def update_triple(self, old_subject, old_relation, old_object, new_subject, new_relation, new_object):
        """
        Updates a triple by deleting the old one and creating a new one.
        """
        self.delete_triple(old_subject, old_relation, old_object)
        return self.add_triple(new_subject, new_relation, new_object)

    def clear_all(self):
        """
        Clears all nodes and relationships from the graph. Use with caution!
        """
        return self.run_query("MATCH (n) DETACH DELETE n")
