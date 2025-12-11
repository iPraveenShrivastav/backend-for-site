"""
API routes for the application.
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, status, Depends, Header
from fastapi.responses import JSONResponse
import re
from app.models.schemas import (
    UploadResponse, ChatRequest, ChatResponse, 
    HealthResponse, ErrorResponse, SignupRequest, LoginRequest, TokenResponse
)
from app.services.document_service import document_service
from app.services.rag_service import rag_service
from app.services.auth_service import auth_service
from app.utils.file_utils import save_uploaded_file, validate_file, get_file_path
from app.utils.vector_store import vector_store
from app.utils.vector_store_pg import pg_vector_store
from app.utils.auth import decode_token
from app.utils.logger import logger
from app.config import settings

router = APIRouter()


async def get_current_user(authorization: str | None = Header(default=None)):
    """Extract and validate bearer token; return user id."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token")
    token = authorization.split(" ", 1)[1]
    user_id = decode_token(token)
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    user = await auth_service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return str(user["id"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint.
    """
    try:
        stats = await pg_vector_store.get_stats() if settings.use_pgvector else vector_store.get_stats()
        return HealthResponse(
            status="healthy",
            message="Server is running",
            vector_store_stats=stats
        )
    except Exception as e:
        logger.error(f"Health check error: {str(e)}")
        return HealthResponse(
            status="unhealthy",
            message=f"Error: {str(e)}"
        )


@router.post("/auth/signup", response_model=TokenResponse)
async def signup(payload: SignupRequest):
    """
    Create a user and return a JWT token.
    """
    if not settings.use_pgvector:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Postgres is required for auth")
    try:
        await auth_service.signup(payload.email, payload.password)
        token = await auth_service.login(payload.email, payload.password)
        return TokenResponse(access_token=token)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Signup error: {str(e)}")
        raise HTTPException(status_code=500, detail="Signup failed")


@router.post("/auth/login", response_model=TokenResponse)
async def login(payload: LoginRequest):
    """
    Login and return a JWT token.
    """
    if not settings.use_pgvector:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Postgres is required for auth")
    try:
        token = await auth_service.login(payload.email, payload.password)
        return TokenResponse(access_token=token)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        raise HTTPException(status_code=500, detail="Login failed")


@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...), user_id: str = Depends(get_current_user)):
    """
    Upload and ingest a document.
    
    Accepts PDF and TXT files.
    """
    try:
        # Read file content
        file_content = await file.read()
        
        # Validate file
        is_valid, error_message = validate_file(file_content, file.filename)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_message
            )
        
        # Save file
        file_path = await save_uploaded_file(file_content, file.filename)
        
        # Ingest document
        result = await document_service.ingest_document(
            file_path,
            file.filename,
            user_id=user_id,
            mime_type=file.content_type,
            size_bytes=len(file_content),
        )
        
        return UploadResponse(
            message="Document uploaded and processed successfully",
            filename=result["filename"],
            chunks_created=result["chunks_created"],
            total_chunks=result["total_chunks"],
            status=result["status"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing document: {str(e)}"
        )


def sanitize_input(text: str, max_length: int = 1000) -> str:
    """
    Sanitize user input to prevent injection attacks.
    
    Args:
        text: Input text
        max_length: Maximum allowed length
        
    Returns:
        Sanitized text
    """
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text.strip())
    
    # Truncate if too long
    if len(text) > max_length:
        text = text[:max_length]
    
    return text


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, user_id: str = Depends(get_current_user)):
    """
    Chat endpoint for asking questions about uploaded documents.
    """
    try:
        if not request.query or not request.query.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Query cannot be empty"
            )
        
        # Sanitize input
        sanitized_query = sanitize_input(request.query)
        # Ensure documents exist
        if settings.use_pgvector:
            stats = await pg_vector_store.get_stats(user_id)
            if stats.get("total_chunks", 0) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="No documents uploaded. Please upload a document first."
                )
        else:
            if vector_store.index is None or vector_store.index.ntotal == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="No documents uploaded. Please upload a document first."
                )

        # Generate answer using RAG
        result = await rag_service.generate_answer(sanitized_query, user_id=user_id)
        
        return ChatResponse(
            answer=result["answer"],
            citations=result["citations"],
            num_sources=result["num_sources"],
            query=result["query"],
            message="success"
        )
        
    except HTTPException:
        raise
    except ValueError as e:
        # Handle OpenAI API errors (quota, rate limits, etc.)
        logger.error(f"Chat error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating answer: {str(e)}"
        )


@router.get("/stats")
async def get_stats(user_id: str = Depends(get_current_user)):
    """
    Get statistics about the vector store.
    """
    try:
        if settings.use_pgvector:
            stats = await pg_vector_store.get_stats(user_id)
        else:
            stats = vector_store.get_stats()
        return {
            "status": "success",
            "data": stats
        }
    except Exception as e:
        logger.error(f"Stats error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving stats: {str(e)}"
        )


@router.delete("/clear")
async def clear_vector_store(user_id: str = Depends(get_current_user)):
    """
    Clear all documents from the vector store.
    """
    try:
        if settings.use_pgvector:
            await pg_vector_store.clear(user_id)
        else:
            vector_store.clear()
        return {
            "status": "success",
            "message": "Vector store cleared successfully"
        }
    except Exception as e:
        logger.error(f"Clear error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error clearing vector store: {str(e)}"
        )

