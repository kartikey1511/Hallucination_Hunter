import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

class LLMGateway:
    def __init__(self):
        # Prefer GOOGLE_API_KEY from env, fallback gracefully
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            # Check if it was saved under GROQ_API_KEY by mistake or just missing
            api_key = os.getenv("GROQ_API_KEY") 
            
        if not api_key:
            raise ValueError("Google API Key not found in environment variables")
            
        genai.configure(api_key=api_key)
        # Use a stable, confirmed model version
        self.model = genai.GenerativeModel('gemini-flash-latest')

    def generate_content(self, prompt: str) -> str:
        import time
        import random
        
        max_retries = 8
        base_delay = 5  # Start with longer delay
        
        for attempt in range(max_retries):
            try:
                # Add a small buffer before every call to prevent burst
                time.sleep(1)
                response = self.model.generate_content(prompt)
                return response.text
            except Exception as e:
                error_msg = str(e).lower()
                if "429" in error_msg or "quota exceeded" in error_msg:
                    # Exponential backoff with jitter
                    delay = (base_delay * (2 ** attempt)) + random.uniform(0, 2)
                    print(f"RATE LIMIT (429): API Quota hit. Waiting {delay:.2f}s... (Attempt {attempt+1}/{max_retries})")
                    time.sleep(delay)
                    continue
                else:
                    print(f"Error calling Gemini: {e}")
                    return ""
        
        print("Max retries exceeded. The Gemini API is currently heavily throttled.")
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
        2. Relations must be concise verbs or verb phrases in ACTIVE VOICE (e.g., DESIGNED, WORKED_AT, BORN_IN).
        3. CANONICAL REPRESENTATION: Regardless of active or passive voice in the text, always model the triple such that:
           - Subject: The Agent/Performer of the action.
           - Relation: The Action in active voice.
           - Object: The Recipient/Target of the action.
           Example: "The ACE was designed by Turing" -> (Turing, DESIGNED, ACE)
           Example: "Turing designed the ACE" -> (Turing, DESIGNED, ACE)
        4. Do not assume facts not present in the text.
        5. Output strictly a JSON list of objects with keys: "subject", "relation", "object".
        6. No markdown formatting, just raw JSON.
        7. Generate as many triplets as possible, don't miss any fact, but at the same time don't hallucinate facts.
        8. Extract BOTH direct AND indirect/inferred facts.
        9. For locations mentioned in context (e.g., "X at Y"), create triplets connecting the subject to both X AND Y.
        
        Example:
        Text: "Turing worked for the Government Code and Cypher School (GC&CS) at Bletchley Park. The Enigma machine codes were broken by him using the bombe method."
        Output: [
            {{"subject": "Turing", "relation": "WORKED_FOR", "object": "Government Code and Cypher School"}},
            {{"subject": "Turing", "relation": "WORKED_AT", "object": "Bletchley Park"}},
            {{"subject": "Turing", "relation": "BROKE", "object": "Enigma machine codes"}},
            {{"subject": "Turing", "relation": "USED", "object": "bombe method"}},
            {{"subject": "bombe method", "relation": "USED_FOR", "object": "breaking Enigma machine codes"}}
        ]
        
        Text:
        {text}

        Output:
        """
        return self.generate_content(prompt)
