# rag/retriever.py - COMPLETE FIXED CODE
from typing import List, Dict, Any

class TaxRetriever:
    def __init__(self, vector_store):
        self.vector_store = vector_store
    
    def get_relevant_context(self, query: str, k: int = 4) -> str:
        """Retrieve relevant context from vector store"""
        try:
            if self.vector_store is None or self.vector_store.index is None:
                return self._get_fallback_context()
            
            results = self.vector_store.search(query, k)
            
            if not results:
                return self._get_fallback_context()
            
            # Format context from results
            context_parts = []
            for i, result in enumerate(results, 1):
                context_parts.append(f"[Relevant Section {i}]\n{result['text'][:500]}...\n")
            
            context = "\n---\n".join(context_parts)
            return context
            
        except Exception as e:
            print(f"Retrieval error: {e}")
            return self._get_fallback_context()
    
    def _get_fallback_context(self) -> str:
        """Provide fallback tax knowledge"""
        return """
        INDIAN TAX LAW - BASIC KNOWLEDGE (2024-25)
        
        OLD REGIME SLABS:
        • Up to ₹2.5L: Nil
        • ₹2.5L-5L: 5%
        • ₹5L-10L: 20%
        • Above ₹10L: 30%
        
        NEW REGIME SLABS:
        • Up to ₹3L: Nil
        • ₹3L-7L: 5%
        • ₹7L-12L: 10%
        • ₹12L-15L: 15%
        • Above ₹15L: 30%
        
        KEY DEDUCTIONS (OLD REGIME):
        • 80C: ₹1.5L (PPF, ELSS, Insurance)
        • 80D: Health Insurance (₹25k-₹75k)
        • 24(b): Home Loan Interest (₹2L)
        • Standard Deduction: ₹50,000 (Both regimes)
        
        SENIOR CITIZENS:
        • 60-79: ₹3L exemption (Old), ₹3L (New)
        • 80+: ₹5L exemption (Old), ₹3L (New)
        """