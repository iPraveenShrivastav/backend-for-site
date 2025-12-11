"""
Database connection utilities for Postgres/Neon with pgvector.
"""
from contextlib import asynccontextmanager
from typing import AsyncIterator
import asyncpg
from app.config import settings
from app.utils.logger import logger


class Database:
    """Thin asyncpg wrapper with lazy pool initialization."""

    def __init__(self):
        self._pool: asyncpg.Pool | None = None

    async def init_pool(self):
        if self._pool is None:
            if not settings.pg_dsn:
                raise RuntimeError("PG_DSN is not configured")
            self._pool = await asyncpg.create_pool(dsn=settings.pg_dsn, min_size=1, max_size=5)
            logger.info("Connected to Postgres / Neon pool")
            await self._ensure_extensions()

    async def _ensure_extensions(self):
        async with self.connection() as conn:
            await conn.execute("CREATE EXTENSION IF NOT EXISTS vector;")
            await conn.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto;")

    @asynccontextmanager
    async def connection(self) -> AsyncIterator[asyncpg.Connection]:
        if self._pool is None:
            await self.init_pool()
        assert self._pool is not None
        async with self._pool.acquire() as conn:
            yield conn

    async def close(self):
        if self._pool:
            await self._pool.close()
            logger.info("Closed Postgres pool")


db = Database()


