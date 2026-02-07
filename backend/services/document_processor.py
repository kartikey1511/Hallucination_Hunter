import json
import re
from typing import List, Dict
from backend.services.llm_gateway import LLMGateway

class DocumentProcessor:
    def __init__(self):
        self.llm = LLMGateway()

    def clean_json_response(self, response: str) -> str:
        """
        Extracts the JSON array or object from a potentially chatty LLM response.
        """
        # Try to find content between ```json and ```
        json_match = re.search(r'```json\s*(.*?)\s*```', response, re.DOTALL)
        if json_match:
            return json_match.group(1).strip()
            
        # Try to find content between ``` and ```
        generic_match = re.search(r'```\s*(.*?)\s*```', response, re.DOTALL)
        if generic_match:
            return generic_match.group(1).strip()
        
        # Fallback: Find the first '[' and the last ']'
        start_idx = response.find('[')
        end_idx = response.rfind(']')
        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
            return response[start_idx:end_idx+1].strip()
            
        return response.strip()

    def process_text(self, text: str) -> List[Dict[str, str]]:
        """
        Takes raw text, sends to LLM for extraction, and parses the JSON result.
        """
        raw_response = self.llm.extract_triples(text)
        print(f"DEBUG: Raw LLM Response length: {len(raw_response)}")
        
        cleaned_response = self.clean_json_response(raw_response)
        
        try:
            triples = json.loads(cleaned_response)
            if isinstance(triples, list):
                print(f"DEBUG: Successfully parsed {len(triples)} triples.")
                return triples
            else:
                print("Warning: LLM did not return a list.")
                # If it returned a single dict, wrap it in a list
                if isinstance(triples, dict):
                    return [triples]
                return []
        except json.JSONDecodeError as e:
            print(f"JSON Parsing Error: {e}")
            print(f"Cleaned Response Sample: {cleaned_response[:100]}...")
            return []
