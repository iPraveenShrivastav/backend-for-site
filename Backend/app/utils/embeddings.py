"""
Embedding generation utilities.
"""
import numpy as np
from typing import List, Union
from sentence_transformers import SentenceTransformer
from openai import OpenAI
from app.config import settings
from app.utils.logger import logger


class EmbeddingGenerator:
    """Handles text embedding generation with lazy loading."""
    
    def __init__(self):
        self._model = None
        self._openai_client = None
        self._dimension = None
        self._model_loaded = False
    
    @property
    def model(self):
        """Lazy load the embedding model only when needed."""
        if not self._model_loaded and settings.embedding_model == "local":
            logger.info(f"Loading local embedding model: {settings.local_embedding_model}")
            self._model = SentenceTransformer(settings.local_embedding_model)
            self._model_loaded = True
            logger.info("Local embedding model loaded successfully")
        return self._model
    
    @property
    def openai_client(self):
        """Lazy load OpenAI client only when needed."""
        if self._openai_client is None and settings.embedding_model == "openai":
            logger.info("Initializing OpenAI client")
            self._openai_client = OpenAI(api_key=settings.openai_api_key)
        return self._openai_client
    
    def generate_embedding(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single text.
        
        Args:
            text: Input text
            
        Returns:
            Embedding vector as numpy array
        """
        if settings.embedding_model == "local":
            embedding = self.model.encode(text, convert_to_numpy=True)
        else:
            response = self.openai_client.embeddings.create(
                model="text-embedding-3-small",
                input=text
            )
            embedding = np.array(response.data[0].embedding)
        
        return embedding.astype('float32')
    
    def generate_embeddings_batch(self, texts: List[str], batch_size: int = 32) -> np.ndarray:
        """
        Generate embeddings for multiple texts (more efficient with batching).
        
        Args:
            texts: List of input texts
            batch_size: Number of texts to process at once (default: 32)
            
        Returns:
            Array of embedding vectors
        """
        if not texts:
            return np.array([])
        
        if settings.embedding_model == "local":
            # Process in batches to avoid memory issues
            all_embeddings = []
            for i in range(0, len(texts), batch_size):
                batch = texts[i:i + batch_size]
                batch_embeddings = self.model.encode(
                    batch, 
                    convert_to_numpy=True, 
                    show_progress_bar=False,
                    batch_size=min(batch_size, len(batch))
                )
                all_embeddings.append(batch_embeddings)
            
            embeddings = np.vstack(all_embeddings) if all_embeddings else np.array([])
        else:
            # OpenAI supports batch processing
            embeddings = []
            for i in range(0, len(texts), batch_size):
                batch = texts[i:i + batch_size]
                try:
                    response = self.openai_client.embeddings.create(
                        model="text-embedding-3-small",
                        input=batch
                    )
                    batch_embeddings = np.array([item.embedding for item in response.data])
                    embeddings.append(batch_embeddings)
                except Exception as e:
                    logger.error(f"Error in batch {i}: {e}")
                    # Fallback to individual processing
                    for text in batch:
                        embedding = self.generate_embedding(text)
                        embeddings.append(embedding.reshape(1, -1))
            
            embeddings = np.vstack(embeddings) if embeddings else np.array([])
        
        return embeddings.astype('float32')
    
    def get_dimension(self) -> int:
        """
        Get the dimension of embeddings (cached).
        
        Returns:
            Embedding dimension
        """
        if self._dimension is None:
            # Cache the dimension to avoid recalculating
            if settings.embedding_model == "local":
                # Use known dimension for common models
                if "MiniLM" in settings.local_embedding_model:
                    self._dimension = 384
                elif "bge" in settings.local_embedding_model.lower():
                    self._dimension = 768
                else:
                    # Fallback: test with dummy text
                    test_embedding = self.generate_embedding("test")
                    self._dimension = test_embedding.shape[0]
            else:
                # OpenAI text-embedding-3-small has 1536 dimensions
                self._dimension = 1536
        
        return self._dimension


embedding_generator = EmbeddingGenerator()

