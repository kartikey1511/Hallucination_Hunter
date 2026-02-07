from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
import os

class EmbeddingService:
    def __init__(self):
        # Load embedding model
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Initialize ChromaDB client (persistent storage)
        persist_directory = os.path.join(os.path.dirname(__file__), '..', '..', 'chroma_db')
        self.chroma_client = chromadb.PersistentClient(path=persist_directory)
        
        # Get or create collection for entity embeddings
        self.entity_collection = self.chroma_client.get_or_create_collection(
            name="entity_embeddings",
            metadata={"hnsw:space": "cosine"}
        )
    
    def encode(self, text: str) -> list:
        """Encode text to embedding vector."""
        return self.model.encode(text).tolist()
    
    def add_entity(self, entity_name: str, entity_type: str = "entity"):
        """Add an entity to the vector store."""
        embedding = self.encode(entity_name)
        # Use entity_name as ID (sanitized)
        entity_id = entity_name.lower().replace(" ", "_")[:50]
        
        self.entity_collection.upsert(
            ids=[entity_id],
            embeddings=[embedding],
            metadatas=[{"name": entity_name, "type": entity_type}],
            documents=[entity_name]
        )
    
    def find_similar_entities(self, query_text: str, top_k: int = 5) -> list:
        """Find entities similar to the query text."""
        query_embedding = self.encode(query_text)
        
        results = self.entity_collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )
        
        # Format results
        matches = []
        if results and results['metadatas']:
            for i, metadata in enumerate(results['metadatas'][0]):
                matches.append({
                    "name": metadata['name'],
                    "type": metadata.get('type', 'entity'),
                    "distance": results['distances'][0][i] if results.get('distances') else 0
                })
        return matches
