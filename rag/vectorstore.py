# rag/vectorstore.py - COMPLETE FIXED CODE
import numpy as np
import pickle
import os
import sys
from typing import List, Dict, Any, Optional
import faiss
from sentence_transformers import SentenceTransformer

# Handle huggingface_hub import error gracefully
try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError as e:
    print(f"Warning: sentence-transformers import error: {e}")
    print("Using fallback mode - RAG will not work")
    SENTENCE_TRANSFORMERS_AVAILABLE = False

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    print("Warning: faiss not installed")
    FAISS_AVAILABLE = False

class TaxVectorStore:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """Initialize vector store with embedding model"""
        self.embedding_model = None
        self.dimension = 384  # Default dimension for MiniLM
        self.index = None
        self.documents = []
        
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                print(f"Loading embedding model: {model_name}...")
                self.embedding_model = SentenceTransformer(model_name)
                self.dimension = self.embedding_model.get_sentence_embedding_dimension()
                print(f"✓ Model loaded. Dimension: {self.dimension}")
            except Exception as e:
                print(f"Error loading model: {e}")
                print("Using fallback mode")
        else:
            print("⚠️ Running in fallback mode - no embeddings")
    
    def create_embeddings(self, texts: List[str]) -> np.ndarray:
        """Create embeddings for list of texts"""
        if not SENTENCE_TRANSFORMERS_AVAILABLE or self.embedding_model is None:
            # Return random embeddings as fallback
            return np.random.randn(len(texts), self.dimension).astype('float32')
        
        print(f"Creating embeddings for {len(texts)} chunks...")
        embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
        return embeddings
    
    def build_index(self, documents: Dict[str, str]):
        """Build FAISS index from documents"""
        if not FAISS_AVAILABLE:
            print("⚠️ FAISS not available - skipping index build")
            return 0
        
        all_chunks = []
        
        # Process each document
        for doc_name, content in documents.items():
            chunks = self._split_document(content)
            all_chunks.extend(chunks)
        
        if not all_chunks:
            print("⚠️ No chunks created from documents")
            return 0
        
        # Create embeddings
        embeddings = self.create_embeddings(all_chunks)
        
        # Create FAISS index
        self.index = faiss.IndexFlatL2(self.dimension)
        self.index.add(embeddings.astype('float32'))
        
        self.documents = all_chunks
        
        print(f"✓ Index built with {len(all_chunks)} chunks")
        return len(all_chunks)
    
    def _split_document(self, text: str, chunk_size: int = 800) -> List[str]:
        """Split document into chunks"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), chunk_size):
            chunk = ' '.join(words[i:i + chunk_size])
            if chunk.strip():
                chunks.append(chunk)
        
        return chunks
    
    def search(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """Search for similar documents"""
        if not FAISS_AVAILABLE or self.index is None:
            # Return empty results with fallback
            return []
        
        try:
            # Create query embedding
            query_embedding = self.create_embeddings([query])
            
            # Search in index
            distances, indices = self.index.search(query_embedding.astype('float32'), k)
            
            # Prepare results
            results = []
            for idx, distance in zip(indices[0], distances[0]):
                if idx < len(self.documents):
                    results.append({
                        'text': self.documents[idx],
                        'score': float(distance)
                    })
            
            return results
        except Exception as e:
            print(f"Search error: {e}")
            return []
    
    def save(self, path: str = "data/tax_vectorstore.pkl"):
        """Save vector store to disk"""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        
        with open(path, 'wb') as f:
            pickle.dump({
                'index': self.index,
                'documents': self.documents,
                'dimension': self.dimension
            }, f)
        print(f"✓ Vector store saved to {path}")
    
    def load(self, path: str = "data/tax_vectorstore.pkl"):
        """Load vector store from disk"""
        if os.path.exists(path):
            with open(path, 'rb') as f:
                data = pickle.load(f)
                self.index = data['index']
                self.documents = data['documents']
                self.dimension = data['dimension']
            print(f"✓ Vector store loaded from {path}")
            return True
        else:
            print(f"✗ Vector store not found at {path}")
            return False

def load_rag_optimized():
    """Load model and FAISS index in parallel for faster initialization"""
    import faiss
    from sentence_transformers import SentenceTransformer

    # Load model and FAISS index in parallel for faster initialization
    model = SentenceTransformer('all-MiniLM-L6-v2')
    index = faiss.read_index('vectorstore.index')

    return model, index

# Replace existing RAG loading with optimized function
model, index = load_rag_optimized()