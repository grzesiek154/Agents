"""
Text chunking module implementing smart text splitting.
Based on concepts from the attached course material about document preparation.
"""

import logging
import re
from typing import List, Dict

logger = logging.getLogger(__name__)


class TextChunker:
    """
    Smart text chunker that preserves context and structure.
    Implements recursive text splitting with overlap as discussed in the course material.
    """
    
    def __init__(self, max_chunk_size: int, chunk_overlap: int = 500):
        """
        Initialize the chunker.
        
        Args:
            max_chunk_size: Maximum size of each chunk in characters
            chunk_overlap: Number of characters to overlap between chunks
        """
        self.max_chunk_size = max_chunk_size
        self.chunk_overlap = chunk_overlap
        
        # Recursive splitting separators (ordered by priority)
        self.separators = [
            "\n\n\n",  # Multiple newlines (section breaks)
            "\n\n",    # Paragraph breaks
            "\n",      # Line breaks
            ". ",      # Sentences
            "! ",      # Exclamations
            "? ",      # Questions
            "; ",      # Semicolons
            ", ",      # Commas
            " ",       # Words
        ]
    
    def chunk_text(self, text: str, document_metadata: Dict = None) -> List[Dict]:
        """
        Split text into chunks using recursive text splitting.
        
        Args:
            text: Text content to chunk
            document_metadata: Optional metadata about the source document
            
        Returns:
            List of chunk dictionaries with text and metadata
        """
        if len(text) <= self.max_chunk_size:
            logger.info("Text fits in single chunk")
            return [{
                'text': text,
                'chunk_index': 0,
                'total_chunks': 1,
                'metadata': document_metadata or {},
            }]
        
        logger.info(f"Chunking text of {len(text)} characters")
        chunks = self._recursive_split(text)
        
        # Add metadata to chunks
        chunk_objects = []
        for idx, chunk_text in enumerate(chunks):
            chunk_objects.append({
                'text': chunk_text,
                'chunk_index': idx,
                'total_chunks': len(chunks),
                'metadata': document_metadata or {},
            })
        
        logger.info(f"Created {len(chunks)} chunks")
        return chunk_objects
    
    def _recursive_split(self, text: str) -> List[str]:
        """
        Recursively split text using hierarchical separators.
        
        Args:
            text: Text to split
            
        Returns:
            List of text chunks
        """
        chunks = []
        
        # Try each separator in order
        for separator in self.separators:
            if separator in text:
                splits = text.split(separator)
                current_chunk = ""
                
                for i, split in enumerate(splits):
                    # Reconstruct with separator (except for last split)
                    if i < len(splits) - 1:
                        split = split + separator
                    
                    # Check if adding this split exceeds limit
                    if len(current_chunk) + len(split) <= self.max_chunk_size:
                        current_chunk += split
                    else:
                        # Save current chunk if not empty
                        if current_chunk.strip():
                            chunks.append(current_chunk.strip())
                        
                        # Start new chunk with overlap
                        if chunks and self.chunk_overlap > 0:
                            # Add overlap from previous chunk
                            overlap_text = chunks[-1][-self.chunk_overlap:]
                            current_chunk = overlap_text + split
                        else:
                            current_chunk = split
                        
                        # If single split is too large, recursively split it
                        if len(current_chunk) > self.max_chunk_size:
                            # Try next separator
                            sub_chunks = self._recursive_split(current_chunk)
                            chunks.extend(sub_chunks[:-1])
                            current_chunk = sub_chunks[-1] if sub_chunks else ""
                
                # Add final chunk
                if current_chunk.strip():
                    chunks.append(current_chunk.strip())
                
                return chunks if chunks else [text]
        
        # If no separator found or text is too large, force split by size
        return self._force_split(text)
    
    def _force_split(self, text: str) -> List[str]:
        """
        Force split text by size when no good separator found.
        
        Args:
            text: Text to split
            
        Returns:
            List of text chunks
        """
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + self.max_chunk_size
            
            # Add overlap if not first chunk
            if start > 0:
                start = max(0, start - self.chunk_overlap)
            
            chunk = text[start:end]
            chunks.append(chunk.strip())
            start = end
        
        return chunks