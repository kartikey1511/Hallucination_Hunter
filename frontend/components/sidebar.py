import streamlit as st
import os

def render_sidebar():
    with st.sidebar:
        st.image("https://img.icons8.com/color/96/000000/search--v1.png", width=50)
        st.title("Settings")
        
        with st.expander("Configuration", expanded=True):
            api_key = st.text_input("Gemini API Key", value=os.getenv("GOOGLE_API_KEY", ""), type="password")
            neo4j_uri = st.text_input("Neo4j URI", value=os.getenv("NEO4J_URI", "bolt://localhost:7687"))
            
            if st.button("Save Config"):
                os.environ["GOOGLE_API_KEY"] = api_key
                os.environ["NEO4J_URI"] = neo4j_uri
                st.success("Config updated!")

        st.markdown("---")
        st.markdown("### System Status")
        st.write("🔴 KG Database: Checking...") # Placeholder for real check
        st.write("🟢 LLM Gateway: Ready")
