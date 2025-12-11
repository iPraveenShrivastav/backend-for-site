"""
File utility functions for document processing.
"""
import os
from pathlib import Path
from typing import Optional
import aiofiles
from app.config import settings
from app.utils.logger import logger


async def save_uploaded_file(file_content: bytes, filename: str) -> Path:
    """
    Save uploaded file to the uploads directory.
    
    Args:
        file_content: File content as bytes
        filename: Original filename
        
    Returns:
        Path to saved file
    """
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(exist_ok=True)
    
    file_path = upload_dir / filename
    
    async with aiofiles.open(file_path, 'wb') as f:
        await f.write(file_content)
    
    logger.info(f"File saved: {file_path}")
    return file_path


def validate_file(file_content: bytes, filename: str) -> tuple[bool, Optional[str]]:
    """
    Validate uploaded file.
    
    Args:
        file_content: File content as bytes
        filename: Original filename
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check file extension
    file_ext = Path(filename).suffix.lower()
    if file_ext not in settings.allowed_extensions:
        return False, f"File type not allowed. Allowed types: {', '.join(settings.allowed_extensions)}"
    
    # Check file size
    max_size_bytes = settings.max_file_size_mb * 1024 * 1024
    if len(file_content) > max_size_bytes:
        return False, f"File size exceeds {settings.max_file_size_mb}MB limit"
    
    # Check if file is empty
    if len(file_content) == 0:
        return False, "File is empty"
    
    return True, None


def get_file_path(filename: str) -> Path:
    """
    Get the full path to an uploaded file.
    
    Args:
        filename: Filename
        
    Returns:
        Path to file
    """
    return Path(settings.upload_dir) / filename

