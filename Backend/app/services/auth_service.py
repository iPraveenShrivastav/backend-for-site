"""
Auth service: user creation and verification.
"""
from fastapi import HTTPException, status
from app.db import db
from app.utils.auth import hash_password, verify_password, create_access_token
from app.utils.logger import logger


class AuthService:
    async def signup(self, email: str, password: str) -> str:
        if len(password.encode("utf-8")) > 72:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password too long; must be 72 bytes or fewer."
            )
        async with db.connection() as conn:
            existing = await conn.fetchval("SELECT id FROM users WHERE email = $1", email)
            if existing:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

            user_id = await conn.fetchval(
                "INSERT INTO users (email, password_hash) VALUES ($1, $2) RETURNING id",
                email,
                hash_password(password),
            )
            logger.info(f"User created {email}")
            return str(user_id)

    async def login(self, email: str, password: str) -> str:
        async with db.connection() as conn:
            row = await conn.fetchrow("SELECT id, password_hash FROM users WHERE email = $1", email)
            if not row or not verify_password(password, row["password_hash"]):
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
            return create_access_token(str(row["id"]))

    async def get_user(self, user_id: str):
        async with db.connection() as conn:
            return await conn.fetchrow("SELECT id, email FROM users WHERE id = $1", user_id)


auth_service = AuthService()


