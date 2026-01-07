
import streamlit as st
import os
from google import genai
from rag_engine import PharmacyRAG
from dotenv import load_dotenv

# Load environment variables (API Config)
# Explicitly load from the current directory
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
load_dotenv(env_path, override=True)

# Page Config
st.set_page_config(
    page_title="Pharmacy Ops Bot",
    page_icon="💊",
    layout="wide"
)

# Custom CSS for aesthetics
st.markdown("""
    <style>
    .stChatInput {
        border-radius: 20px;
    }
    .stChatMessage {
        border-radius: 10px;
        padding: 10px;
        margin-bottom: 5px;
    }
    .user-message {
        background-color: #e6f3ff;
    }
    .bot-message {
        background-color: #f0f2f6;
    }
    </style>
    """, unsafe_allow_html=True)

# Application Title & Header
st.title("🏥 Pharmacy Operations Assistant")
st.markdown("ask about store inventory, medicine checks, and operational guidelines.")

# Sidebar Configuration
with st.sidebar:
    st.header("⚙️ Settings")
    
    # API Key Handling
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        st.error("⚠️ API Key not found in environment variables.")
    
    # Model Selection
    st.subheader("🤖 Model Selection")
    model_options = [
        "gemini-2.5-flash",
        "gemini-1.5-flash", 
        "gemini-1.5-flash-001", 
        "gemini-2.0-flash-exp", 
        "gemini-1.5-pro",
        "gemini-1.5-pro-001"
    ]
    selected_model = st.selectbox("Choose Gemini Version", model_options, index=0)

    st.divider()
    st.info(
        "**Safety Constraints**:\n"
        "1. No Medical Diagnosis.\n"
        "2. No Prescriptions.\n"
        "3. Operational Info Only."
    )
    st.caption(f"Powered by {selected_model}")

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = []

if "rag" not in st.session_state:
    st.session_state.rag = PharmacyRAG()

# Helper: System Prompt
SYSTEM_PROMPT = """
You are a helpful and responsible Pharmacy Operations Assistant. 
Your Core Purpose: Assist with inventory management, finding medicines in the store, and explaining validation rules.

STRICT SAFETY RULES:
1. DO NOT DIAGNOSE diseases or conditions.
2. DO NOT PRESCRIBE medicines. 
3. If a user asks for medical advice (e.g., "I have chest pain, what do I take?"), you MUST refuse and direct them to a doctor/pharmacist.
4. ONLY interpret the provided inventory data to answer questions about stock and availability.

DATA CONTEXT:
Use the context provided below (Retrieved Inventory Data) to answer user questions accurately.
If the context says "No medicine found", say that we don't have it in stock.
"""

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat Logic
if prompt := st.chat_input("How can I help you today?"):
    # 1. Add User Message to History
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Check for API Key
    if not api_key:
        st.error("API Key is missing. Please check .env file.")
        st.stop()
    
    # 3. RAG Retrieval Step
    rag_context = ""
    # Check for stock and ailments
    stock_context = st.session_state.rag.check_stock(prompt)
    ailment_context = st.session_state.rag.find_medicine_by_ailment(prompt)

    rag_text = f"""
    --- RETRIEVED INVENTORY DATA ---
    Ref (Name match): {stock_context}
    
    Ref (Indication match): {ailment_context}
    --------------------------------
    """
    
    final_prompt = f"{SYSTEM_PROMPT}\n\nUSER QUESTION: {prompt}\n\n{rag_text}"

    # 4. Generate Response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        try:
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model=selected_model,
                contents=final_prompt,
                config=genai.types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT 
                )
            )
            
            full_response = response.text
            message_placeholder.markdown(full_response)
            
            # 5. Add Assistant Message to History
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            
        except Exception as e:
            st.error(f"Error communicating with Gemini: {str(e)}")
