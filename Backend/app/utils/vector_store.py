"""
Vector store using FAISS for semantic search.
"""
import faiss
import numpy as np
import pickle
from pathlib import Path
from typing import List, Dict, Optional
from app.config import settings
from app.utils.logger import logger


class VectorStore:
    """Manages vector storage and retrieval using FAISS."""
    
    def __init__(self):
        self.index: Optional[faiss.Index] = None
        self.metadata: List[Dict] = []
        self.dimension = settings.vector_dimension
        self.store_path = Path(settings.vector_store_dir)
        self.store_path.mkdir(exist_ok=True)
    
    def initialize_index(self, dimension: int):
        """
        Initialize or reset the FAISS index.
        
        Args:
            dimension: Dimension of embedding vectors
        """
        self.dimension = dimension
        self.index = faiss.IndexFlatL2(dimension)
        self.metadata = []
        logger.info(f"Initialized FAISS index with dimension {dimension}")
    
    def add_embeddings(self, embeddings: np.ndarray, chunks: List[Dict]):
        """
        Add embeddings and their metadata to the index.
        
        Args:
            embeddings: Array of embedding vectors
            chunks: List of chunk dictionaries with metadata
        """
        if self.index is None:
            self.initialize_index(embeddings.shape[1])
        
        # Validate dimensions
        if embeddings.shape[1] != self.dimension:
            raise ValueError(f"Embedding dimension {embeddings.shape[1]} doesn't match index dimension {self.dimension}")
        
        # Add to FAISS index
        self.index.add(embeddings)
        
        # Store metadata
        start_idx = len(self.metadata)
        for i, chunk in enumerate(chunks):
            self.metadata.append({
                **chunk,
                "index": start_idx + i
            })
        
        logger.info(f"Added {len(chunks)} chunks to vector store. Total: {self.index.ntotal}")
    
    def search(self, query_embedding: np.ndarray, k: int = None) -> List[Dict]:
        """
        Search for similar chunks.
        
        Args:
            query_embedding: Query embedding vector
            k: Number of results to return
            
        Returns:
            List of chunk dictionaries with similarity scores
        """
        if self.index is None or self.index.ntotal == 0:
            logger.warning("Vector store is empty")
            return []
        
        k = k or settings.top_k_chunks
        k = min(k, self.index.ntotal)
        
        # Reshape for FAISS (needs 2D array)
        query_embedding = query_embedding.reshape(1, -1)
        
        # Search
        distances, indices = self.index.search(query_embedding, k)
        
        # Retrieve chunks with metadata
        results = []
        for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
            if idx < len(self.metadata):
                chunk_data = self.metadata[idx].copy()
                chunk_data["similarity_score"] = float(distance)
                chunk_data["rank"] = i + 1
                results.append(chunk_data)
        
        logger.info(f"Retrieved {len(results)} chunks for query")
        return results
    
    def clear(self):
        """Clear all data from the vector store."""
        self.index = None
        self.metadata = []
        logger.info("Vector store cleared")
    
    def get_stats(self) -> Dict:
        """
        Get statistics about the vector store.
        
        Returns:
            Dictionary with stats
        """
        return {
            "total_chunks": self.index.ntotal if self.index else 0,
            "dimension": self.dimension,
            "sources": list(set(chunk["source"] for chunk in self.metadata))
        }
    
    def save(self, filename: str = "vector_store"):
        """
        Save vector store to disk.
        
        Args:
            filename: Base filename (without extension)
        """
        if self.index is None:
            logger.warning("No index to save")
            return
        
        index_path = self.store_path / f"{filename}.faiss"
        metadata_path = self.store_path / f"{filename}.pkl"
        
        faiss.write_index(self.index, str(index_path))
        with open(metadata_path, 'wb') as f:
            pickle.dump(self.metadata, f)
        
        logger.info(f"Vector store saved to {self.store_path}")
    
    def load(self, filename: str = "vector_store") -> bool:
        """
        Load vector store from disk.
        
        Args:
            filename: Base filename (without extension)
            
        Returns:
            True if loaded successfully, False otherwise
        """
        index_path = self.store_path / f"{filename}.faiss"
        metadata_path = self.store_path / f"{filename}.pkl"
        
        if not index_path.exists() or not metadata_path.exists():
            logger.warning(f"Vector store files not found: {self.store_path}")
            return False
        
        try:
            self.index = faiss.read_index(str(index_path))
            with open(metadata_path, 'rb') as f:
                self.metadata = pickle.load(f)
            
            self.dimension = self.index.d
            logger.info(f"Vector store loaded: {self.index.ntotal} chunks")
            return True
        except Exception as e:
            logger.error(f"Error loading vector store: {str(e)}")
            return False


vector_store = VectorStore()

