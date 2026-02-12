# app.py - COMPLETE FIXED CODE
import streamlit as st
import json
import requests
import pandas as pd
import os
import sys
from datetime import datetime
from PyPDF2 import PdfReader

# Add rag module to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'rag'))

from rag.vectorstore import TaxVectorStore
from rag.retriever import TaxRetriever
from rag.loader import DocumentLoader

# ==================== YOUR NGROK URL ====================
OLLAMA_API = "https://interaccessory-indisputably-sabine.ngrok-free.dev/api/generate"
MODEL = "qwen2.5-coder"

# ==================== PAGE CONFIG ====================
st.set_page_config(
    page_title="AI Tax Planner",
    page_icon="💰",
    layout="wide"
)

# ==================== SESSION STATE ====================
if 'user_profile' not in st.session_state:
    st.session_state.user_profile = {
        'age_category': 'Below 60',
        'residential_status': 'Resident',
        'income_sources': ['Salary'],
        'marital_status': 'Single',
        'dependents': [],
        'housing_status': 'Rent',
        'existing_loans': {},
        'annual_income': 1000000,
        'financial_year': '2024-25'
    }

if 'rag_initialized' not in st.session_state:
    st.session_state.rag_initialized = False

if 'vector_store' not in st.session_state:
    st.session_state.vector_store = None

if 'retriever' not in st.session_state:
    st.session_state.retriever = None

if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

# ==================== HELPER FUNCTIONS ====================
def initialize_rag():
    """Initialize RAG system"""
    try:
        # Create directories
        os.makedirs("tax_docs", exist_ok=True)
        os.makedirs("data", exist_ok=True)
        
        # Load documents
        loader = DocumentLoader()
        documents = loader.load_directory("tax_docs")
        
        # Create vector store
        vs = TaxVectorStore()
        
        if documents:
            vs.build_index(documents)
            vs.save("data/tax_vectorstore.pkl")
        else:
            st.warning("No tax documents found. Using basic knowledge.")
        
        # Create retriever
        retriever = TaxRetriever(vs)
        
        st.session_state.vector_store = vs
        st.session_state.retriever = retriever
        st.session_state.rag_initialized = True
        
        return True
        
    except Exception as e:
        st.error(f"Error initializing RAG: {str(e)}")
        return False

def call_llm(query: str, profile: dict = None):
    """Call LLM with your ngrok URL"""
    
    system_prompt = """You are an expert Indian tax advisor.
    
    For TAX PLANNING queries:
    Provide a table with 2 OLD regime and 2 NEW regime suggestions.
    Format:
    | Regime | Suggestion | Benefit | Section |
    | Old 1 | ... | ... | ... |
    | Old 2 | ... | ... | ... |
    | New 1 | ... | ... | ... |
    | New 2 | ... | ... | ... |
    
    For GENERAL queries:
    Answer in 2-4 clear lines.
    
    Consider user's profile and be specific."""
    
    profile_info = json.dumps(profile, indent=2) if profile else "No profile"
    
    prompt = f"""{system_prompt}

USER PROFILE:
{profile_info}

QUERY: {query}

RESPONSE:"""
    
    try:
        response = requests.post(
            OLLAMA_API,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "temperature": 0.3
            },
            timeout=30
        )
        
        if response.status_code == 200:
            return response.json().get("response", "No response")
        else:
            return f"Error: API returned {response.status_code}"
            
    except Exception as e:
        return f"Error: {str(e)}"

def main():
    st.title("💰 AI Tax Planner")
    
    # Sidebar
    with st.sidebar:
        st.header("Navigation")
        page = st.radio("Go to", ["Home", "Profile", "Chat", "Planning"])
        
        st.markdown("---")
        
        # RAG Status
        if st.session_state.rag_initialized:
            st.success("✅ RAG Ready")
        else:
            st.warning("⚠️ RAG Not Ready")
            if st.button("Initialize RAG"):
                with st.spinner("Initializing..."):
                    if initialize_rag():
                        st.success("Ready!")
                        st.rerun()
        
        st.markdown("---")
        st.info(f"Using API: {OLLAMA_API[:50]}...")
    
    # Home Page
    if page == "Home":
        st.subheader("Welcome to AI Tax Planner")
        
        if not st.session_state.rag_initialized:
            st.warning("⚠️ Please initialize RAG system first")
        
        st.markdown("""
        ### Features:
        1. **Profile Setup** - Enter your tax profile
        2. **Tax Planning** - Get 2 Old + 2 New regime suggestions
        3. **Chat** - Ask tax questions
        4. **RAG System** - Uses tax documents for accurate answers
        """)
    
    # Profile Page
    elif page == "Profile":
        st.subheader("Your Tax Profile")
        
        with st.form("profile_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                age = st.selectbox("Age Category", 
                                 ["Below 60", "Senior (60-79)", "Super Senior (80+)"])
                residence = st.selectbox("Residential Status", 
                                       ["Resident", "NRI"])
                marital = st.selectbox("Marital Status", 
                                     ["Single", "Married"])
            
            with col2:
                income = st.number_input("Annual Income (₹)", 0, 10000000, 1000000, 50000)
                housing = st.selectbox("Housing Status", 
                                     ["Rent", "Own House", "Company Provided"])
            
            st.markdown("### Income Sources")
            sources = []
            if st.checkbox("Salary"): sources.append("Salary")
            if st.checkbox("Business"): sources.append("Business")
            if st.checkbox("Capital Gains"): sources.append("Capital Gains")
            if st.checkbox("Other"): sources.append("Other")
            
            # Salary slip upload
            st.sidebar.header("Profile Section")
            salary_slip = st.sidebar.file_uploader("Upload your salary slip (PDF)", type="pdf")
            if salary_slip is not None:
                pdf_reader = PdfReader(salary_slip)
                salary_data = "\n".join(page.extract_text() for page in pdf_reader.pages)
                st.sidebar.text_area("Extracted Salary Slip Data", salary_data, height=200)
            
            if st.form_submit_button("Save Profile"):
                st.session_state.user_profile = {
                    'age_category': age,
                    'residential_status': residence,
                    'marital_status': marital,
                    'annual_income': income,
                    'housing_status': housing,
                    'income_sources': sources,
                    'dependents': [],
                    'existing_loans': {}
                }
                st.success("Profile saved!")
    
    # Chat Page
    elif page == "Chat":
        st.subheader("Chat with Tax Expert")
        
        # Display chat history
        for chat in st.session_state.chat_history[-10:]:
            if chat["role"] == "user":
                st.markdown(f"**You:** {chat['message']}")
            else:
                st.markdown(f"**AI:** {chat['message']}")
                st.markdown("---")
        
        # Chat input
        user_input = st.text_input("Ask your tax question:")
        
        if st.button("Send") and user_input:
            st.session_state.chat_history.append({"role": "user", "message": user_input})
            
            with st.spinner("Thinking..."):
                response = call_llm(user_input, st.session_state.user_profile)
                st.session_state.chat_history.append({"role": "ai", "message": response})
                st.rerun()
    
    # Planning Page
    elif page == "Planning":
        st.subheader("Tax Planning Suggestions")
        
        if not st.session_state.user_profile['annual_income']:
            st.warning("Please complete your profile first")
        else:
            if st.button("Get Tax Planning Suggestions"):
                with st.spinner("Generating tax plan..."):
                    query = "Give me tax planning suggestions with 2 Old regime and 2 New regime options in a table"
                    response = call_llm(query, st.session_state.user_profile)
                    
                    st.markdown(response)

if __name__ == "__main__":
    main()