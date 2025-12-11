"""
Document ingestion service.
"""
from pathlib import Path
from typing import Dict, Optional
import numpy as np
from app.utils.document_processor import document_processor
from app.utils.embeddings import embedding_generator
from app.utils.vector_store import vector_store
from app.utils.vector_store_pg import pg_vector_store
from app.utils.logger import logger
from app.config import settings


class DocumentService:
    """Handles document ingestion and processing."""
    
    async def ingest_document(self, file_path: Path, filename: str, user_id: str, mime_type: Optional[str] = None, size_bytes: Optional[int] = None) -> Dict:
        """
        Ingest a document: extract, chunk, embed, and store.
        
        Args:
            file_path: Path to document file
            filename: Original filename
            user_id: Owner user id
            
        Returns:
            Dictionary with ingestion results
        """
        try:
            # Extract text
            logger.info(f"Extracting text from {filename}")
            text = document_processor.extract_text(file_path)
            
            if not text or len(text.strip()) == 0:
                raise ValueError("No text extracted from document")
            
            # Chunk text
            logger.info(f"Chunking text from {filename}")
            chunks = document_processor.chunk_text(text, filename)
            
            if not chunks:
                raise ValueError("No chunks created from document")
            
            # Generate embeddings (optimized batch processing)
            logger.info(f"Generating embeddings for {len(chunks)} chunks")
            chunk_texts = [chunk["text"] for chunk in chunks]
            
            # Use adaptive batch size based on number of chunks
            batch_size = min(32, max(8, len(chunks) // 4)) if len(chunks) > 10 else len(chunks)
            embeddings = embedding_generator.generate_embeddings_batch(chunk_texts, batch_size=batch_size)
            
            # Get actual dimension from embeddings
            actual_dimension = embeddings.shape[1]
            if settings.embedding_dimension and settings.embedding_dimension != actual_dimension:
                logger.warning(f"Configured embedding dimension {settings.embedding_dimension} differs from actual {actual_dimension}; using actual.")
                settings.embedding_dimension = actual_dimension
            elif not settings.embedding_dimension:
                settings.embedding_dimension = actual_dimension
            
            if settings.use_pgvector:
                doc_id = await pg_vector_store.add_document(user_id, filename, mime_type, size_bytes)
                await pg_vector_store.add_embeddings(doc_id, chunks, embeddings)
                total_chunks = (await pg_vector_store.get_stats(user_id)).get("total_chunks", len(chunks))
            else:
                # Initialize or update vector store
                if vector_store.index is None:
                    vector_store.initialize_index(actual_dimension)
                elif vector_store.dimension != actual_dimension:
                    error_msg = (
                        f"Dimension mismatch detected. Existing index has dimension {vector_store.dimension}, "
                        f"but new embeddings have dimension {actual_dimension}. "
                        f"Please clear the vector store first or ensure consistent embedding models."
                    )
                    logger.error(error_msg)
                    raise ValueError(error_msg)
                
                # Add to vector store
                vector_store.add_embeddings(embeddings, chunks)
                total_chunks = vector_store.index.ntotal

            result = {
                "filename": filename,
                "chunks_created": len(chunks),
                "total_chunks": total_chunks,
                "status": "success"
            }
            
            logger.info(f"Successfully ingested {filename}: {len(chunks)} chunks")
            return result
            
        except Exception as e:
            logger.error(f"Error ingesting document {filename}: {str(e)}")
            raise


document_service = DocumentService()

