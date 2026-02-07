import streamlit as st
import pandas as pd
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from backend.services.kg_manager import KGManager

def render_kb_manager():
    st.header("📚 Knowledge Base Manager")
    st.markdown("View, edit, and manage the facts stored in your Knowledge Graph.")
    
    # Initialize KG Manager
    try:
        kg = KGManager()
    except Exception as e:
        st.error(f"Failed to connect to Neo4j: {e}")
        return
    
    # Tabs for different operations
    tab1, tab2, tab3 = st.tabs(["📋 View All Facts", "➕ Add New Fact", "🗑️ Manage"])
    
    with tab1:
        st.subheader("All Facts in Knowledge Graph")
        
        # Fetch all triples
        try:
            triples = kg.get_all_triples(limit=200)
            
            if triples:
                # Convert to DataFrame for nice display
                df = pd.DataFrame(triples)
                
                # Reorder columns
                columns_order = ['subject', 'relation', 'object', 'confidence', 'source']
                df = df[[col for col in columns_order if col in df.columns]]
                
                # Display stats
                col1, col2, col3 = st.columns(3)
                col1.metric("Total Facts", len(triples))
                col2.metric("Unique Subjects", df['subject'].nunique() if 'subject' in df.columns else 0)
                col3.metric("Unique Relations", df['relation'].nunique() if 'relation' in df.columns else 0)
                
                # Search/Filter
                search_term = st.text_input("🔍 Search facts", placeholder="Type to filter...")
                
                if search_term:
                    mask = df.apply(lambda row: search_term.lower() in str(row).lower(), axis=1)
                    df = df[mask]
                
                # Display table with selection
                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "subject": st.column_config.TextColumn("Subject", width="medium"),
                        "relation": st.column_config.TextColumn("Relation", width="medium"),
                        "object": st.column_config.TextColumn("Object", width="medium"),
                        "confidence": st.column_config.NumberColumn("Confidence", format="%.2f"),
                        "source": st.column_config.TextColumn("Source", width="small"),
                    }
                )
            else:
                st.info("📭 No facts in the Knowledge Graph yet. Add some using the Knowledge Builder!")
                
        except Exception as e:
            st.error(f"Error fetching triples: {e}")
    
    with tab2:
        st.subheader("Add New Fact")
        st.markdown("Manually add a fact (triple) to the Knowledge Graph.")
        
        with st.form("add_fact_form"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                new_subject = st.text_input("Subject", placeholder="e.g., Alan Turing")
            with col2:
                new_relation = st.text_input("Relation", placeholder="e.g., BORN_IN")
            with col3:
                new_object = st.text_input("Object", placeholder="e.g., 1912")
            
            new_source = st.text_input("Source (optional)", placeholder="e.g., Wikipedia")
            
            submitted = st.form_submit_button("➕ Add Fact", use_container_width=True)
            
            if submitted:
                if new_subject and new_relation and new_object:
                    try:
                        kg.add_triple(new_subject, new_relation, new_object, source=new_source or "Manual")
                        st.success(f"✅ Added: ({new_subject})-[{new_relation}]->({new_object})")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Failed to add fact: {e}")
                else:
                    st.warning("Please fill in Subject, Relation, and Object.")
    
    with tab3:
        st.subheader("Delete Facts")
        st.markdown("Remove specific facts from the Knowledge Graph.")
        
        # Get all triples for selection
        try:
            triples = kg.get_all_triples(limit=200)
            
            if triples:
                # Create options for selectbox
                options = [f"({t['subject']})-[{t['relation']}]->({t['object']})" for t in triples]
                
                selected = st.selectbox("Select fact to delete", options)
                
                if selected:
                    # Parse the selected option
                    idx = options.index(selected)
                    triple = triples[idx]
                    
                    st.warning(f"⚠️ You are about to delete: **{selected}**")
                    
                    if st.button("🗑️ Delete This Fact", type="primary"):
                        try:
                            kg.delete_triple(triple['subject'], triple['relation'], triple['object'])
                            st.success("✅ Fact deleted successfully!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Failed to delete: {e}")
                            
                st.divider()
                
                # Danger zone
                with st.expander("⚠️ Danger Zone", expanded=False):
                    st.error("**Clear All Data** - This will delete ALL facts from the Knowledge Graph!")
                    
                    confirm = st.text_input("Type 'DELETE ALL' to confirm")
                    
                    if st.button("🗑️ Clear All Data", type="secondary"):
                        if confirm == "DELETE ALL":
                            try:
                                kg.clear_all()
                                st.success("All data has been cleared.")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Failed to clear: {e}")
                        else:
                            st.warning("Please type 'DELETE ALL' to confirm.")
            else:
                st.info("No facts to manage.")
                
        except Exception as e:
            st.error(f"Error: {e}")
