# 🕵️ KG-RAG Hallucination Hunter

An advanced AI auditing system that uses **Knowledge Graph Augmented Retrieval (KG-RAG)** to detect and attribute hallucinations in LLM outputs. Anchoring Large Language Models in structured symbolic truth.

## 🚀 Key Features

-   **Hybrid Verification Engine**: Combines deterministic graph matching, semantic embedding similarity, and an LLM-based referee for high-fidelity fact-checking.
-   **Knowledge Builder**: Automatically extract atomic triples from trusted documents and populate a Neo4j Knowledge Graph.
-   **Semantic Linking**: Uses `all-MiniLM-L6-v2` embeddings and HNSW indexing for robust entity and relation alignment.
-   **API Resilience**: Built-in exponential backoff and burst prevention for stable operation on Gemini/Groq free tiers.
-   **Interactive Visualization**: Explore the constructed Knowledge Graph directly in the UI.
-   **Comprehensive Reporting**: Generates LaTeX-ready project reports summarizing architecture and verification results.

## 🛠️ Tech Stack

-   **Frontend**: Streamlit
-   **Graph DB**: Neo4j
-   **Vector DB**: ChromaDB
-   **LLM**: Google Gemini (gemini-1.5-flash) / Groq (Llama 3.3)
-   **Embeddings**: Sentence-Transformers (`all-MiniLM-L6-v2`)

## 📦 Setup & Installation

1.  **Clone the Repository**:
    ```bash
    git clone <repository-url>
    cd Hallucination_Hunter
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Environment Configuration**:
    Create a `.env` file in the root directory:
    ```env
    GOOGLE_API_KEY=your_gemini_key
    NEO4J_URI=bolt://localhost:7687
    NEO4J_USERNAME=neo4j
    NEO4J_PASSWORD=your_password
    ```

4.  **Run the Application**:
    ```bash
    streamlit run frontend/app.py
    ```

## 🎯 Usage Guide

1.  **Build Knowledge**: Go to the **Knowledge Builder** page, paste a trusted article (e.g., a biography), and click "Process and Add to KG".
2.  **Hunt Hallucinations**: Go to the **Hallucination Hunter** page, paste any text you want to audit, and click "Audit Content".
3.  **Manage Facts**: Use the **KB Manager** to view, edit, or delete specific triples from your database.

## 📐 Architecture

-   `backend/services/`: Core logic for extraction, graph management, and verification.
-   `frontend/pages/`: Modular Streamlit UI layouts.
-   `chroma_db/`: Local persistent vector storage for entity linking.

## 📄 License
MIT License - Created for the Dataforge Hackathon.
