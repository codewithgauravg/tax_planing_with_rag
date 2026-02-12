# rag/loader.py - COMPLETE FIXED CODE
import os
from typing import Dict, List

class DocumentLoader:
    def __init__(self):
        self.supported_formats = ['.txt', '.pdf']
    
    def load_txt(self, file_path: str) -> str:
        """Load text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Error loading {file_path}: {e}")
            return ""
    
    def load_directory(self, directory_path: str) -> Dict[str, str]:
        """Load all documents from directory"""
        docs = {}
        
        if not os.path.exists(directory_path):
            os.makedirs(directory_path, exist_ok=True)
            return docs
        
        for filename in os.listdir(directory_path):
            file_path = os.path.join(directory_path, filename)
            
            if filename.endswith('.txt'):
                content = self.load_txt(file_path)
                if content:
                    docs[filename] = content
                    print(f"✓ Loaded: {filename}")
        
        return docs
    
    def chunk_text(self, text: str, chunk_size: int = 800) -> List[str]:
        """Split text into chunks"""
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), chunk_size):
            chunk = ' '.join(words[i:i + chunk_size])
            if chunk.strip():
                chunks.append(chunk)
        
        return chunks