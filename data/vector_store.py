import os
from typing import List, Dict, Any
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

class VectorStore:
    """
    Manages the Vector Database (FAISS) for semantic memory.
    Fallback from ChromaDB due to Windows build issues.
    """
    def __init__(self, persist_dir="data/faiss_index"):
        self.persist_dir = persist_dir
        self.output_path = os.path.join(persist_dir, "index")
        
        # Initialize Embeddings
        print("Loading Embedding Model (all-MiniLM-L6-v2)...")
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        
        # Load or Create Index
        if os.path.exists(self.output_path):
            try:
                print(f"Loading FAISS index from {persist_dir}...")
                self.db = FAISS.load_local(
                    self.output_path, 
                    self.embeddings, 
                    allow_dangerous_deserialization=True # Local file, safe
                )
            except Exception as e:
                print(f"Error loading index: {e}. Creating new.")
                self.db = None
        else:
            self.db = None

    def add_contacts(self, contacts_data: List[Dict]):
        """
        Add multiple contacts to the vector store.
        contacts_data: list of dicts with 'text' and 'metadata'
        """
        texts = [c['text'] for c in contacts_data]
        metadatas = [c['metadata'] for c in contacts_data]
        
        if self.db is None:
            self.db = FAISS.from_texts(texts, self.embeddings, metadatas=metadatas)
        else:
            self.db.add_texts(texts, metadatas=metadatas)
            
        self._save()
        print(f"Added {len(texts)} contacts to Vector Store.")

    def search_contacts(self, query: str, limit: int = 3) -> List[Dict]:
        """
        Semantic search for contacts.
        Ex: "Call the python developer" -> returns Sajjad
        """
        if self.db is None:
            return []
            
        docs = self.db.similarity_search_with_score(query, k=limit)
        
        results = []
        for doc, score in docs:
            # Score is L2 distance (lower is better)
            # We can convert to similarity if needed, but raw is fine
            results.append({
                "text": doc.page_content,
                "metadata": doc.metadata,
                "score": float(score)
            })
        return results

    def _save(self):
        """Save index to disk"""
        if self.db:
            os.makedirs(self.output_path, exist_ok=True)
            self.db.save_local(self.output_path)
