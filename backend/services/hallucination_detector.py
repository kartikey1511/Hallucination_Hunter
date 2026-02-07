from typing import List, Dict, Any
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
                matching_relation_facts = []
                
                for potential in verification_result:
                    pot_obj = potential['object'].lower()
                    pot_rel = potential['relation'].lower()
                    claim_obj = str(obj).lower()
                    claim_rel = str(relation).lower()
                    
                    # Check if both relation and object match
                    if (pot_rel in claim_rel or claim_rel in pot_rel) and \
                       (pot_obj in claim_obj or claim_obj in pot_obj):
                        best_match = potential
                        break
                    
                    # Track facts with matching relation (for contradiction proof)
                    if pot_rel in claim_rel or claim_rel in pot_rel:
                        matching_relation_facts.append(potential)
                
                if best_match:
                    status = "SUPPORTED"
                    explanation = f"✅ Verified: ({best_match['subject']})-[{best_match['relation']}]->({best_match['object']})"
                    overall_score += 1
                elif matching_relation_facts:
                    # Same subject + same relation, but DIFFERENT object = CONTRADICTION
                    status = "CONTRADICTED"
                    contradicting_fact = matching_relation_facts[0]
                    explanation = (
                        f"❌ CONTRADICTION DETECTED!\n"
                        f"   📝 Claim states: ({subject})-[{relation}]->({obj})\n"
                        f"   📚 KG has: ({contradicting_fact['subject']})-[{contradicting_fact['relation']}]->({contradicting_fact['object']})\n"
                        f"   ⚠️ The objects don't match: '{obj}' vs '{contradicting_fact['object']}'"
                    )
                else:
                    # Found subject but no matching relation
                    status = "UNVERIFIABLE"
                    known_facts = [f"[{p['relation']}]->{p['object']}" for p in verification_result[:3]]
                    explanation = (
                        f"⚠️ Entity '{subject}' found, but relation '{relation}' not in KG.\n"
                        f"   Known facts about this entity: {'; '.join(known_facts)}"
                    )
            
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
