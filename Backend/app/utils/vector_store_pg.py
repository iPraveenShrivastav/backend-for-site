"""
Postgres/Neon pgvector-backed vector store.
"""
from typing import List, Dict, Any
import numpy as np
from app.db import db
from app.config import settings
from app.utils.logger import logger


class PgVectorStore:
    """Manages chunk persistence and similarity search in Postgres."""

    async def ensure_schema(self):
        """Create tables if they do not exist (dev convenience)."""
        dim = settings.embedding_dimension or settings.vector_dimension
        ddl = f"""
        CREATE TABLE IF NOT EXISTS users (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            email text UNIQUE NOT NULL,
            password_hash text NOT NULL,
            created_at timestamptz DEFAULT now()
        );

        CREATE TABLE IF NOT EXISTS documents (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            user_id uuid REFERENCES users(id) ON DELETE CASCADE,
            filename text NOT NULL,
            mime_type text,
            size_bytes bigint,
            status text DEFAULT 'processed',
            created_at timestamptz DEFAULT now()
        );

        CREATE TABLE IF NOT EXISTS chunks (
            id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            document_id uuid REFERENCES documents(id) ON DELETE CASCADE,
            chunk_index int NOT NULL,
            text text NOT NULL,
            token_count int,
            embedding vector({dim})
        );

        CREATE INDEX IF NOT EXISTS idx_chunks_ivfflat ON chunks USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
        CREATE INDEX IF NOT EXISTS idx_chunks_document ON chunks (document_id);
        """
        async with db.connection() as conn:
            await conn.execute(ddl)
            logger.info("Ensured pgvector schema exists")

    async def add_document(self, user_id: str, filename: str, mime_type: str | None, size_bytes: int | None):
        """Insert a document row and return its id."""
        async with db.connection() as conn:
            doc_id = await conn.fetchval(
                """
                INSERT INTO documents (user_id, filename, mime_type, size_bytes)
                VALUES ($1, $2, $3, $4)
                RETURNING id
                """,
                user_id,
                filename,
                mime_type,
                size_bytes,
            )
            return str(doc_id)

    async def add_embeddings(self, document_id: str, chunks: List[Dict], embeddings: np.ndarray):
        """Bulk insert chunk rows with embeddings."""
        async with db.connection() as conn:
            records = []
            for chunk, emb in zip(chunks, embeddings):
                # chunk_id format "<source>_chunk_<index>"
                idx_str = chunk["chunk_id"].split("_chunk_")[-1]
                try:
                    idx = int(idx_str)
                except ValueError:
                    idx = 0
                # pgvector expects a vector literal; pass as text and cast
                emb_str = "[" + ",".join(str(float(x)) for x in emb.tolist()) + "]"
                records.append(
                    (
                        document_id,
                        idx,
                        chunk["text"],
                        chunk.get("token_count", 0),
                        emb_str,
                    )
                )
            await conn.executemany(
                """
                INSERT INTO chunks (document_id, chunk_index, text, token_count, embedding)
                VALUES ($1, $2, $3, $4, $5::vector)
                """,
                records,
            )
            logger.info(f"Inserted {len(records)} chunks into Postgres store")

    async def search(self, user_id: str, query_embedding: np.ndarray, k: int) -> List[Dict[str, Any]]:
        """Return top-k chunks for a user via pgvector similarity."""
        emb_str = "[" + ",".join(str(float(x)) for x in query_embedding.tolist()) + "]"
        async with db.connection() as conn:
            rows = await conn.fetch(
                """
                SELECT c.id,
                       c.document_id,
                       d.filename,
                       c.chunk_index,
                       c.text,
                       c.token_count,
                       1 - (c.embedding <=> $1) AS similarity
                FROM chunks c
                JOIN documents d ON d.id = c.document_id
                WHERE c.document_id IN (SELECT id FROM documents WHERE user_id = $2)
                ORDER BY c.embedding <=> $1
                LIMIT $3
                """,
                emb_str,
                user_id,
                k,
            )
        results = []
        for i, row in enumerate(rows):
            results.append(
                {
                    "chunk_id": f"{row['document_id']}_chunk_{row['chunk_index']}",
                    "source": row["filename"],
                    "text": row["text"],
                    "token_count": row["token_count"],
                    "similarity_score": float(row["similarity"]),
                    "rank": i + 1,
                }
            )
        return results

    async def clear(self, user_id: str | None = None):
        async with db.connection() as conn:
            if user_id:
                await conn.execute(
                    "DELETE FROM chunks WHERE document_id IN (SELECT id FROM documents WHERE user_id = $1)",
                    user_id,
                )
                await conn.execute("DELETE FROM documents WHERE user_id = $1", user_id)
            else:
                await conn.execute("TRUNCATE chunks, documents RESTART IDENTITY CASCADE")
        logger.info("Cleared pgvector store")

    async def get_stats(self, user_id: str | None = None) -> Dict[str, Any]:
        async with db.connection() as conn:
            if user_id:
                total_chunks = await conn.fetchval(
                    "SELECT COUNT(*) FROM chunks WHERE document_id IN (SELECT id FROM documents WHERE user_id = $1)",
                    user_id,
                )
                sources = await conn.fetch(
                    "SELECT filename FROM documents WHERE user_id = $1",
                    user_id,
                )
            else:
                total_chunks = await conn.fetchval("SELECT COUNT(*) FROM chunks")
                sources = await conn.fetch("SELECT filename FROM documents")

        return {
            "total_chunks": int(total_chunks or 0),
            "dimension": settings.embedding_dimension or settings.vector_dimension,
            "sources": [r["filename"] for r in sources],
        }


pg_vector_store = PgVectorStore()


