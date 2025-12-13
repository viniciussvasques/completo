"""
Document processing for RAG ingestion
"""
import os
import re
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import logging
from datetime import datetime
import hashlib

logger = logging.getLogger(__name__)

try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    logger.warning("PyPDF2 not available, PDF processing disabled")

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False
    logger.warning("python-docx not available, DOCX processing disabled")


class DocumentProcessor:
    """Process various document types for RAG ingestion"""

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def process_file(self, file_path: str, metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Process a file and return chunks with metadata"""
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        file_extension = file_path.suffix.lower()

        try:
            if file_extension == '.txt':
                content = self._process_text_file(file_path)
            elif file_extension == '.pdf':
                content = self._process_pdf_file(file_path)
            elif file_extension == '.docx':
                content = self._process_docx_file(file_path)
            elif file_extension == '.md':
                content = self._process_markdown_file(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_extension}")

            # Generate document ID
            doc_id = self._generate_document_id(file_path, content)

            # Prepare metadata
            doc_metadata = {
                "source": str(file_path),
                "filename": file_path.name,
                "file_type": file_extension[1:],  # Remove the dot
                "file_size": file_path.stat().st_size,
                "uploaded_at": datetime.utcnow().isoformat(),
                "document_id": doc_id,
                **(metadata or {})
            }

            # Chunk the content
            chunks = self._chunk_text(content, doc_metadata)

            logger.info(f"Processed {file_path.name}: {len(chunks)} chunks generated")
            return chunks

        except Exception as e:
            logger.error(f"Failed to process {file_path}: {e}")
            raise

    def _process_text_file(self, file_path: Path) -> str:
        """Process plain text file"""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()

    def _process_pdf_file(self, file_path: Path) -> str:
        """Process PDF file"""
        if not PDF_AVAILABLE:
            raise ImportError("PyPDF2 not available for PDF processing")

        text = ""
        with open(file_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        return text

    def _process_docx_file(self, file_path: Path) -> str:
        """Process Word document"""
        if not DOCX_AVAILABLE:
            raise ImportError("python-docx not available for DOCX processing")

        doc = Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text

    def _process_markdown_file(self, file_path: Path) -> str:
        """Process markdown file"""
        # For now, treat as plain text (could be enhanced with markdown parsing)
        return self._process_text_file(file_path)

    def _chunk_text(self, text: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Split text into chunks with overlap"""
        if not text.strip():
            return []

        # Clean and normalize text
        text = self._clean_text(text)

        chunks = []
        start = 0
        chunk_id = 0

        while start < len(text):
            # Find the end of this chunk
            end = start + self.chunk_size

            # If we're not at the end, try to find a good breaking point
            if end < len(text):
                # Look for sentence endings within the last 100 characters
                last_period = text.rfind('.', end - 100, end)
                last_newline = text.rfind('\n', end - 100, end)

                # Use the latest good breaking point
                break_point = max(last_period, last_newline)
                if break_point > start:
                    end = break_point + 1

            # Extract chunk
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunk_metadata = {
                    **metadata,
                    "chunk_id": f"{metadata['document_id']}_chunk_{chunk_id}",
                    "chunk_start": start,
                    "chunk_end": end,
                    "chunk_length": len(chunk_text),
                    "total_length": len(text)
                }

                chunks.append({
                    "id": chunk_metadata["chunk_id"],
                    "content": chunk_text,
                    "metadata": chunk_metadata
                })

                chunk_id += 1

            # Move start position with overlap
            start = max(start + 1, end - self.chunk_overlap)

        return chunks

    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove excessive whitespace
        text = re.sub(r'\n\s*\n\s*\n', '\n\n', text)
        text = re.sub(r'[ \t]+', ' ', text)

        # Remove control characters but keep newlines
        text = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f]', '', text)

        return text.strip()

    def _generate_document_id(self, file_path: Path, content: str) -> str:
        """Generate a unique document ID"""
        # Use file path and content hash for uniqueness
        content_hash = hashlib.md5(content.encode('utf-8')).hexdigest()[:8]
        path_hash = hashlib.md5(str(file_path).encode('utf-8')).hexdigest()[:8]
        timestamp = int(datetime.utcnow().timestamp())

        return f"doc_{path_hash}_{content_hash}_{timestamp}"

    def get_supported_extensions(self) -> List[str]:
        """Get list of supported file extensions"""
        extensions = ['.txt', '.md']
        if PDF_AVAILABLE:
            extensions.append('.pdf')
        if DOCX_AVAILABLE:
            extensions.append('.docx')
        return extensions
