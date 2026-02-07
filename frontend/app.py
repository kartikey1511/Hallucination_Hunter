import streamlit as st
import sys
import os

# Add project root to path so we can import backend
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from frontend.components.sidebar import render_sidebar
from frontend.pages.upload_page import render_upload_page
from frontend.pages.hunter_page import render_hunter_page
from frontend.pages.kb_manager_page import render_kb_manager

st.set_page_config(
    page_title="KG-RAG Hallucination Hunter",
    page_icon="🕵️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for modern look
st.markdown("""
<style>
    .reportview-container {
        background: #0e1117;
    }
    .main .block-container {
        padding-top: 2rem;
    }
    h1 {
        color: #00e676; 
    }
    .stButton>button {
        color: #ffffff;
        background-color: #00e676;
        border-radius: 8px;
        border: none;
    }
</style>
""", unsafe_allow_html=True)

def main():
    render_sidebar()
    
    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", ["Knowledge Builder", "Hallucination Hunter", "KB Manager"])
    
    if page == "Knowledge Builder":
        render_upload_page()
    elif page == "Hallucination Hunter":
        render_hunter_page()
    elif page == "KB Manager":
        render_kb_manager()

if __name__ == "__main__":
    main()
