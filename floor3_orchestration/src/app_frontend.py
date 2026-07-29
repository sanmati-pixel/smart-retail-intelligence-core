import streamlit as st
import requests

st.set_page_config(page_title="Multimodal Retail Assistant", page_icon="🛍️", layout="wide")

st.title("🛍️ Smart Retail Multimodal AI Workspace")
st.subheader("Simultaneous Text, Vision, and Audio Processing Engine")
st.write("Interact with your localized AI Agent by typing, uploading receipts/images, or submitting voice files.")

# Setup two layout columns
col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("### 📥 Input Panel")
    text_input = st.text_input("Customer Query", placeholder="Type your text question here...")
    
    uploaded_image = st.file_uploader("Upload Product Image or Receipt (Vision)", type=["png", "jpg", "jpeg"])
    uploaded_audio = st.file_uploader("Upload Customer Voice Recording (Audio)", type=["wav", "mp3", "m4a"])
    
    submit_btn = st.button("Execute Multimodal Request", type="primary")

with col2:
    st.markdown("### 📤 AI Agent Response Dashboard")
    
    if submit_btn:
        if not text_input and not uploaded_image and not uploaded_audio:
            st.error("Please provide at least one input modality (Text, Image, or Audio).")
        else:
            with st.spinner("Processing local AI models & executing agent routing matrix..."):
                try:
                    # Prepare multi-part form data payload matching our FastAPI signature
                    files = {}
                    data = {}
                    
                    if text_input:
                        data["text_query"] = text_input
                    if uploaded_image:
                        files["image"] = (uploaded_image.name, uploaded_image.getvalue(), uploaded_image.type)
                    if uploaded_audio:
                        files["audio"] = (uploaded_audio.name, uploaded_audio.getvalue(), uploaded_audio.type)
                        
                    # Request to local backend core
                    backend_url = "http://127.0.0.1:8000/chat/multimodal"
                    response = requests.post(backend_url, data=data, files=files)
                    
                    if response.status_code == 200:
                        result = response.json()
                        
                        # Display AI Answer beautifully
                        st.success("Analysis Complete!")
                        st.markdown(f"#### 🤖 Agent Response:\n{result.get('ai_agent_response')}")
                        
                        # Display deep processing logs underneath
                        with st.expander("🔍 View Extracted Modality Context Logs"):
                            st.json(result.get("processed_inputs"))
                            st.text_area("Unified Combined System Prompt String Sent:", value=result.get("unified_prompt_sent_to_agent"))
                    else:
                        st.error(f"Backend Server returned an error code: {response.status_code}")
                        st.json(response.json())
                        
                except Exception as e:
                    st.error(f"Failed to connect to backend engine: {str(e)}")