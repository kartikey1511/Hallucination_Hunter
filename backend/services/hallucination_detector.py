from typing import List, Dict, Any
import numpy as np
from backend.services.document_processor import DocumentProcessor
from backend.services.kg_manager import KGManager

class HallucinationDetector:
    def __init__(self):
        self.processor = DocumentProcessor()
        self.kg = KGManager()

    def analyze_text(self, text: str) -> Dict[str, Any]:
        """
        Main entry point. Decomposes text into claims and verifies each against the KG.
        """
        # Step 1: Decompose text into triples
        claims = self.processor.process_text(text)
        
        results = []
        overall_score = 0
        
        # Pre-calculate embeddings for claim components if needed
        # (Though we can do it inside the loop for simplicity for now)
        
        for claim in claims:
            subject = claim.get("subject")
            relation = claim.get("relation")
            obj = claim.get("object")
            
            # Step 2: Verify against KG
            verification_result = self.kg.verify_claim(subject, relation, obj)
            
            status = "UNVERIFIABLE"
            explanation = "No matching facts found in the Knowledge Graph."
            
            # Check for exact match (structure: [s, r, o])
            if verification_result and 's' in verification_result[0]:
                 status = "SUPPORTED"
                 explanation = f"Found exact matching fact: ({subject})-[{relation}]->({obj})"
                 overall_score += 1

            # Check for fuzzy match (structure: [{'subject':..., 'relation':..., 'object':...}])
            elif verification_result and 'subject' in verification_result[0]:
                best_match = None
                partial_match = None
                matching_relation_facts = []
                
                # Get embedding for the claim relation
                claim_rel_emb = self.kg.embedding_service.model.encode(str(relation))
                
                for potential in verification_result:
                    pot_obj = potential['object'].lower()
                    pot_rel = potential['relation']
                    claim_obj = str(obj).lower()
                    claim_rel = str(relation).lower()
                    
                    # 1. Relation Semantic Similarity
                    pot_rel_emb = self.kg.embedding_service.model.encode(str(pot_rel))
                    relation_similarity = np.dot(claim_rel_emb, pot_rel_emb) / (np.linalg.norm(claim_rel_emb) * np.linalg.norm(pot_rel_emb))
                    
                    # 2. Object Matching
                    obj_match = (pot_obj in claim_obj or claim_obj in pot_obj)
                    
                    # 3. Decision Logic
                    # Relation threshold: 0.6 (eased from 0.7 for more robustness)
                    if relation_similarity > 0.6:
                        if obj_match:
                            best_match = potential
                            break
                        
                        # Word overlap for object (more lenient)
                        pot_obj_words = set(str(pot_obj).lower().split())
                        claim_obj_words = set(str(claim_obj).lower().split())
                        if pot_obj_words & claim_obj_words:
                            partial_match = potential
                        
                        # Track facts with matching relation (for contradiction proof)
                        matching_relation_facts.append(potential)
                
                if best_match:
                    status = "SUPPORTED"
                    explanation = f"✅ Verified: ({best_match['subject']})-[{best_match['relation']}]->({best_match['object']})"
                    overall_score += 1
                elif partial_match:
                    status = "SUPPORTED"
                    explanation = f"✅ Semantic match found: ({partial_match['subject']})-[{partial_match['relation']}]->({partial_match['object']})\n   (Relation similarity: {relation_similarity:.2f})"
                    overall_score += 0.8
                elif verification_result:
                    # NEW: LLM Fallback Referee with Debugging
                    kg_context = "\n".join([f"- ({p['subject']})-[{p['relation']}]->({p['object']})" for p in verification_result[:15]])
                    
                    referee_prompt = f"""
                    You are a Fact-Checking Referee. 
                    Does the following Knowledge Graph context support the user's claim?
                    
                    CLAIM: ({subject})-[{relation}]->({obj})
                    
                    KG CONTEXT:
                    {kg_context}
                    
                    Rules:
                    1. Be lenient with synonyms (e.g., 'HELPED_BREAK' is supported by 'DEVISED_TECHNIQUES_FOR_SPEEDING_THE_BREAKING_OF').
                    2. Logical Inference: If Hut 8 is led by Turing, and Turing is at Bletchley Park, then Hut 8 is likely at Bletchley Park.
                    3. If there's a direct contradiction (different dates/numbers/distinct entities), say NO.
                    4. Output format: "RESULT | EXPLANATION"
                    
                    Result must be one of:
                    - SUPPORTED | <reason>
                    - CONTRADICTED | <reason>
                    - UNVERIFIABLE | <reason>
                    
                    Decision:
                    """
                    ref_res = self.processor.llm.generate_content(referee_prompt).strip()
                    print(f"DEBUG - Claim: {subject} {relation} {obj}")
                    print(f"DEBUG - Referee Decision: {ref_res}")
                    
                    if "SUPPORTED" in ref_res.upper():
                        status = "SUPPORTED"
                        explanation = "✅ " + ref_res.split("|")[-1].strip()
                        overall_score += 0.9
                    elif "CONTRADICTED" in ref_res.upper():
                        status = "CONTRADICTED"
                        explanation = "❌ " + ref_res.split("|")[-1].strip()
                    else:
                        # Final fallback
                        unique_rels = sorted(list(set([p['relation'] for p in verification_result])))
                        status = "UNVERIFIABLE"
                        explanation = (
                            f"⚠️ facts found, but referee couldn't confirm support.\n"
                            f"   Relations known: {', '.join(unique_rels[:8])}"
                        )
                else:
                    status = "UNVERIFIABLE"
                    explanation = "No matching facts or entities found in the Knowledge Graph."
            
            results.append({
                "claim": claim,
                "status": status,
                "explanation": explanation
            })

        return {
            "original_text": text,
            "analysis": results,
            "trust_score": overall_score / len(claims) if claims else 0
        }
