import json
import re
from typing import List, Dict
from backend.services.llm_gateway import LLMGateway

class DocumentProcessor:
    def __init__(self):
        self.llm = LLMGateway()

    def clean_json_response(self, response: str) -> str:
        """
        Cleans potential markdown formatting from LLM JSON response.
        """
        response = response.strip()
        if response.startswith("```json"):
            response = response[7:]
        if response.startswith("```"):
            response = response[3:]
        if response.endswith("```"):
            response = response[:-3]
        return response.strip()

    def process_text(self, text: str) -> List[Dict[str, str]]:
        """
        Takes raw text, sends to LLM for extraction, and parses the JSON result.
        """
        raw_response = self.llm.extract_triples(text)
        cleaned_response = self.clean_json_response(raw_response)
        
        try:
            triples = json.loads(cleaned_response)
            if isinstance(triples, list):
                return triples
            else:
                print("Warning: LLM did not return a list.")
                return []
        except json.JSONDecodeError as e:
            print(f"JSON Parsing Error: {e}")
            print(f"Raw Response: {raw_response}")
            return []
