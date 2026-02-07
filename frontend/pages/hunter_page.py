import streamlit as st
from backend.services.hallucination_detector import HallucinationDetector

def render_hunter_page():
    st.title("🕵️ Hallucination Hunter")
    st.markdown("verify AI-generated content against your trusted Knowledge Graph.")
    
    claim_text = st.text_area("Paste LLM Output / Text to Audit", height=200)
    
    if st.button("Audit Content"):
        if not claim_text:
            st.warning("Please provide text to audit.")
            return

        with st.spinner("Analyzing claims against Knowledge Graph..."):
            try:
                detector = HallucinationDetector()
                report = detector.analyze_text(claim_text)
                
                # Score visualization
                score = report['trust_score'] * 100
                st.metric("Trust Score", f"{score:.1f}%")
                
                if score < 50:
                    st.error("High risk of hallucination detected.")
                elif score < 80:
                    st.warning("Some claims could not be verified.")
                else:
                    st.success("Content appears factual based on known data.")
                
                st.markdown("### detailed Analysis")
                for item in report['analysis']:
                    status = item['status']
                    claim = item['claim']
                    explanation = item['explanation']
                    
                    if status == "SUPPORTED":
                        icon = "✅"
                        color = "green"
                    elif status == "CONTRADICTED":
                        icon = "❌"
                        color = "red"
                    else:
                        icon = "❓"
                        color = "gray"
                        
                    with st.expander(f"{icon} {claim['subject']} {claim['relation']} {claim['object']}"):
                        st.markdown(f"**Status:** :{color}[{status}]")
                        st.write(f"**Explanation:** {explanation}")
                        
            except Exception as e:
                st.error(f"Analysis failed: {str(e)}")
