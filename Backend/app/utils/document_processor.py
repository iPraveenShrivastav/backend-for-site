"""
Document processing utilities for extracting and chunking text.
"""
import pdfplumber
from pathlib import Path
from typing import List, Dict
import tiktoken
from app.config import settings
from app.utils.logger import logger


class DocumentProcessor:
    """Handles document extraction and chunking."""
    
    def __init__(self):
        self.encoding = tiktoken.get_encoding("cl100k_base")
    
    def extract_text_from_pdf(self, file_path: Path) -> str:
        """
        Extract text from PDF file (optimized).
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Extracted text
        """
        text_parts = []
        page_count = 0
        try:
            with pdfplumber.open(file_path) as pdf:
                page_count = len(pdf.pages)
                # Process pages more efficiently
                for page_num, page in enumerate(pdf.pages, 1):
                    try:
                        page_text = page.extract_text()
                        if page_text and page_text.strip():
                            text_parts.append(f"\n\n--- Page {page_num} ---\n\n{page_text}")
                    except Exception as e:
                        logger.warning(f"Error extracting page {page_num}: {e}")
                        continue
            
            text = "".join(text_parts)
            if not text or len(text.strip()) == 0:
                raise ValueError("No text could be extracted from PDF")
            
            logger.info(f"Extracted {len(text)} characters from PDF: {file_path.name} ({page_count} pages)")
            return text
        except Exception as e:
            logger.error(f"Error extracting PDF {file_path}: {str(e)}")
            raise
    
    def extract_text_from_txt(self, file_path: Path) -> str:
        """
        Extract text from TXT file.
        
        Args:
            file_path: Path to TXT file
            
        Returns:
            Extracted text
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
            logger.info(f"Extracted {len(text)} characters from TXT: {file_path.name}")
            return text
        except Exception as e:
            logger.error(f"Error extracting TXT {file_path}: {str(e)}")
            raise
    
    def extract_text(self, file_path: Path) -> str:
        """
        Extract text from document based on file extension.
        
        Args:
            file_path: Path to document
            
        Returns:
            Extracted text
        """
        file_ext = file_path.suffix.lower()
        
        if file_ext == ".pdf":
            return self.extract_text_from_pdf(file_path)
        elif file_ext == ".txt":
            return self.extract_text_from_txt(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")
    
    def count_tokens(self, text: str) -> int:
        """
        Count tokens in text.
        
        Args:
            text: Input text
            
        Returns:
            Number of tokens
        """
        return len(self.encoding.encode(text))
    
    def chunk_text(self, text: str, source: str) -> List[Dict]:
        """
        Split text into chunks with overlap.
        
        Args:
            text: Input text
            source: Source document name
            
        Returns:
            List of chunk dictionaries with text and metadata
        """
        chunks = []
        
        # Tokenize the entire text
        tokens = self.encoding.encode(text)
        
        if len(tokens) <= settings.chunk_size:
            # Text fits in one chunk
            chunks.append({
                "text": text,
                "chunk_id": f"{source}_chunk_0",
                "source": source,
                "start_token": 0,
                "end_token": len(tokens),
                "token_count": len(tokens)
            })
            return chunks
        
        # Split into chunks with overlap
        chunk_id = 0
        start_idx = 0
        
        while start_idx < len(tokens):
            end_idx = min(start_idx + settings.chunk_size, len(tokens))
            
            # Extract chunk tokens
            chunk_tokens = tokens[start_idx:end_idx]
            chunk_text = self.encoding.decode(chunk_tokens)
            
            chunks.append({
                "text": chunk_text,
                "chunk_id": f"{source}_chunk_{chunk_id}",
                "source": source,
                "start_token": start_idx,
                "end_token": end_idx,
                "token_count": len(chunk_tokens)
            })
            
            # Move start index with overlap
            start_idx = end_idx - settings.chunk_overlap
            chunk_id += 1
        
        logger.info(f"Created {len(chunks)} chunks from {source}")
        return chunks


document_processor = DocumentProcessor()

