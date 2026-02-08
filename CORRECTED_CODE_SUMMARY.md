# ✅ Indian Tax RAG Chatbot - CORRECTED & RUNNING

## 🔧 Issue Fixed

**Problem:** The code was looking for `taxreform.pdf` but the actual file was named `tax_law_new_rule.pdf`

**Solution:** Updated line 16 in `app.py` to use the correct filename:
```python
reader = PdfReader("tax_law_new_rule.pdf")
```

## 🚀 Application Status

✅ **RUNNING SUCCESSFULLY**

- **Local URL:** http://localhost:8501
- **Network URL:** http://10.24.50.125:8501

## 📋 How to Use

1. **Virtual Environment:** Already activated (`.venv`)
2. **Dependencies:** All installed from `requirements.txt`
3. **Running the App:** 
   ```bash
   streamlit run app.py
   ```

## 💡 Features

- **PDF Processing:** Reads and chunks the tax law PDF document
- **Vector Search:** Uses FAISS with HuggingFace embeddings for similarity search
- **AI Response:** Connects to Ollama API (qwen2.5-coder model) for intelligent responses
- **Structured Output:** Returns JSON with tax tables and explanations
- **Streamlit UI:** Clean and simple interface for asking tax questions

## 🧩 Dependencies

- streamlit >= 1.32.0
- requests >= 2.31.0
- pypdf >= 4.0.0
- langchain >= 0.1.20
- langchain-community >= 0.0.38
- langchain-text-splitters >= 0.0.1
- faiss-cpu >= 1.8.0
- sentence-transformers >= 2.6.0

## 📝 Code Structure

1. **Vector Store Building** (Lines 14-46):
   - Reads PDF
   - Extracts text from pages
   - Splits into chunks
   - Creates FAISS vector store with embeddings

2. **UI Components** (Lines 51-106):
   - Text input for questions
   - Similarity search for relevant context
   - API call to Ollama
   - Display results in table and text format

## 🌐 API Configuration

- **Ollama API:** https://interaccessory-indisputably-sabine.ngrok-free.dev/api/generate
- **Model:** qwen2.5-coder

## ⚠️ Important Notes

- The app caches the vector store using `@st.cache_resource` for faster subsequent runs
- PDF must contain extractable text (not scanned images)
- API timeout set to 120 seconds
- Returns structured JSON with tax tables and explanations
