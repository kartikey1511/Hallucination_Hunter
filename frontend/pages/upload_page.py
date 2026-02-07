import streamlit as st
from backend.services.document_processor import DocumentProcessor
from backend.services.kg_manager import KGManager

def render_upload_page():
    st.title("📚 Knowledge Builder")
    st.markdown("Add trusted documents to build your Knowledge Graph.")
    
    with st.form("ingest_form"):
        text_input = st.text_area("Paste Trusted Text / Article", height=300)
        source_name = st.text_input("Source Name (e.g., specific guideline, book title)")
        submitted = st.form_submit_button("Process and Add to KG")
        
    if submitted:
        if not text_input:
            st.warning("Please enter some text.")
            return
            
        with st.spinner("Extracting facts and populating Graph..."):
            try:
                # Initialize services
                processor = DocumentProcessor()
                kg = KGManager()
                
                # Extract
                triples = processor.process_text(text_input)
                st.info(f"Extracted {len(triples)} facts.")
                
                # Ingest
                count = 0
                for triple in triples:
                    kg.add_triple(
                        triple['subject'], 
                        triple['relation'], 
                        triple['object'], 
                        source=source_name
                    )
                    count += 1
                    
                st.success(f"Successfully added {count} facts to the Knowledge Graph!")
                kg.close()
                
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
