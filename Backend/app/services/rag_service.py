"""
RAG (Retrieval-Augmented Generation) service.
"""
from typing import List, Dict, Optional
from openai import OpenAI, APIError, RateLimitError, APIConnectionError
from app.config import settings
from app.utils.embeddings import embedding_generator
from app.utils.vector_store import vector_store
from app.utils.vector_store_pg import pg_vector_store
from app.utils.logger import logger


class RAGService:
    """Handles RAG pipeline: retrieval and answer generation."""
    
    def __init__(self):
        self.openai_client = OpenAI(api_key=settings.openai_api_key)
    
    async def retrieve_context(self, query: str, k: int = None, user_id: Optional[str] = None) -> List[Dict]:
        """
        Retrieve relevant context chunks for a query.
        
        Args:
            query: User query
            k: Number of chunks to retrieve
            user_id: Owner user id (required when using pgvector)
            
        Returns:
            List of relevant chunks with metadata
        """
        # Generate query embedding
        query_embedding = embedding_generator.generate_embedding(query)
        
        # Search vector store
        if settings.use_pgvector:
            if not user_id:
                raise ValueError("user_id required when pgvector is enabled")
            results = await pg_vector_store.search(user_id, query_embedding, k or settings.top_k_chunks)
        else:
            results = vector_store.search(query_embedding, k=k)
        
        return results
    
    def construct_prompt(self, query: str, context_chunks: List[Dict]) -> str:
        """
        Construct prompt with context and query.
        
        Args:
            query: User query
            context_chunks: Retrieved context chunks
            
        Returns:
            Formatted prompt string
        """
        if not context_chunks:
            return f"""You are a helpful assistant. The user asked: "{query}"

However, no relevant context was found in the uploaded documents. Please respond that you don't have enough information to answer this question based on the available documents."""

        # Format context
        context_parts = []
        for i, chunk in enumerate(context_chunks, 1):
            context_parts.append(
                f"[{i}] Source: {chunk.get('source', 'Unknown')}\n"
                f"Content: {chunk['text']}\n"
            )
        
        context_text = "\n".join(context_parts)
        
        prompt = f"""You are a helpful assistant that answers questions based ONLY on the provided context from uploaded documents. 

IMPORTANT RULES:
1. Answer using ONLY the information provided in the context below.
2. If the answer cannot be found in the context, say "I don't have enough information to answer this question based on the uploaded documents."
3. Do not make up information or use knowledge outside the provided context.
4. Be concise and accurate.
5. If relevant, mention which source document the information comes from.

Context from documents:
{context_text}

User Question: {query}

Answer:"""
        
        return prompt
    
    async def generate_answer(self, query: str, context_chunks: List[Dict] = None, user_id: Optional[str] = None) -> Dict:
        """
        Generate answer using RAG pipeline.
        
        Args:
            query: User query
            context_chunks: Optional pre-retrieved chunks (if None, will retrieve)
            user_id: Owner user id for pgvector retrieval
            
        Returns:
            Dictionary with answer, citations, and metadata
        """
        try:
            # Retrieve context if not provided
            if context_chunks is None:
                context_chunks = await self.retrieve_context(query, user_id=user_id)
            
            # Construct prompt
            prompt = self.construct_prompt(query, context_chunks)
            
            # Generate answer using LLM
            try:
                response = self.openai_client.chat.completions.create(
                    model=settings.llm_model,
                    messages=[
                        {"role": "system", "content": "You are a helpful assistant that answers questions based on provided document context."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=settings.llm_temperature,
                    max_tokens=500
                )
                
                answer = response.choices[0].message.content.strip()
            except RateLimitError as e:
                error_msg = (
                    "OpenAI API rate limit exceeded or quota exceeded. "
                    "Please check your OpenAI account billing and quota at https://platform.openai.com/account/billing. "
                    "You may need to add credits or upgrade your plan."
                )
                logger.error(f"OpenAI Rate Limit Error: {str(e)}")
                raise ValueError(error_msg) from e
            except APIConnectionError as e:
                error_msg = (
                    "Failed to connect to OpenAI API. Please check your internet connection "
                    "and try again later."
                )
                logger.error(f"OpenAI Connection Error: {str(e)}")
                raise ValueError(error_msg) from e
            except APIError as e:
                error_msg = f"OpenAI API error: {str(e)}"
                logger.error(f"OpenAI API Error: {str(e)}")
                raise ValueError(error_msg) from e
            
            # Prepare citations
            citations = []
            seen_sources = set()
            for chunk in context_chunks:
                source = str(chunk.get("source", "Unknown"))
                if source in seen_sources:
                    continue
                seen_sources.add(source)
                citations.append({
                    "source": source,
                    "chunk_id": chunk.get("chunk_id", ""),
                    "text_excerpt": chunk["text"][:200] + "..." if len(chunk["text"]) > 200 else chunk["text"],
                    "similarity_score": chunk.get("similarity_score", 0)
                })
            
            result = {
                "answer": answer,
                "citations": citations,
                "num_sources": len(context_chunks),
                "query": query
            }
            
            logger.info(f"Generated answer for query: {query[:50]}...")
            return result
            
        except Exception as e:
            logger.error(f"Error generating answer: {str(e)}")
            raise


rag_service = RAGService()

