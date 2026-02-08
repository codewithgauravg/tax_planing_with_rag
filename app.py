import streamlit as st
import requests
import json

from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

# ================= CONFIG =================
OLLAMA_API = "https://interaccessory-indisputably-sabine.ngrok-free.dev/api/generate"
MODEL = "qwen2.5-coder"

@st.cache_resource
def build_vectorstore():
    reader = PdfReader("tax_law_new_rule.pdf")

    texts = []
    for i, page in enumerate(reader.pages):
        page_text = page.extract_text()
        if page_text and page_text.strip():
            texts.append(page_text)

    # 🚨 HARD STOP if no text
    if not texts:
        st.error("❌ No readable text found in PDF. The PDF may be scanned.")
        st.stop()

    full_text = "\n".join(texts)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100
    )
    chunks = splitter.split_text(full_text)

    # 🚨 HARD STOP if chunking failed
    if not chunks:
        st.error("❌ Text found but chunking failed.")
        st.stop()

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    return FAISS.from_texts(chunks, embeddings)


vectorstore = build_vectorstore()

# ================= UI =================
st.title("🇮🇳 Indian Tax RAG Chatbot")

question = st.text_input("Ask a tax question")

if st.button("Ask"):
    if not question.strip():
        st.warning("Please enter a question")
    else:
        docs = vectorstore.similarity_search(question, k=4)
        context = "\n".join(d.page_content for d in docs)

        prompt = f"""
You are an Indian Tax Expert.

RULES:
1. Respond ONLY in valid JSON
2. Always include a TABLE
3. Explanation must be EXACTLY 2 simple lines
4. No extra text outside JSON

JSON FORMAT:
{{
  "table": [
    {{
      "item": "",
      "rule": "",
      "amount": ""
    }}
  ],
  "explanation": ""
}}

CONTEXT:
{context}

QUESTION:
{question}
"""

        payload = {
            "model": MODEL,
            "prompt": prompt,
            "stream": False
        }

        response = requests.post(OLLAMA_API, json=payload, timeout=120)
        response.raise_for_status()

        result = json.loads(response.json()["response"])

        st.subheader("📊 Tax Breakdown")
        st.table(result["table"])

        st.subheader("📝 Explanation")
        st.success(result["explanation"])
