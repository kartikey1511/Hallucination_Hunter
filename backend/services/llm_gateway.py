import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

class LLMGateway:
    def __init__(self):
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-flash-latest')

    def generate_content(self, prompt: str) -> str:
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"Error calling Gemini: {e}")
            return ""

    def extract_triples(self, text: str) -> str:
        """
        Specialized prompt for triple extraction.
        Returns a JSON-formatted string of triples.
        """
        prompt = f"""
        You are a precise Knowledge Graph construction agent.
        Identify all factual claims in the text below and extract them as atomic triples: (Subject, Relation, Object).
        
        Rules:
        1. Subjects and Objects must be specific named entities or clear concepts.
        2. Relations must be concise verbs or verb phrases (e.g., HAS_CONDITION, LOCATED_IN, PUBLISHED_BY).
        3. Do not assume facts not present in the text.
        4. Output strictly a JSON list of objects with keys: "subject", "relation", "object".
        5. No markdown formatting, just raw JSON.

        Text:
        {text}

        Output:
        """
        return self.generate_content(prompt)
