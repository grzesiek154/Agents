"""
Document processor for Markdown files.
UPDATED: Uses MarkdownLoader instead of PDFLoader.
"""

import logging
from typing import List, Dict, Optional
from pathlib import Path

from .markdown_loader import MarkdownLoader
from .text_chunker import TextChunker
from .llm_client import LLMClient
from .response_formatter import ResponseFormatter
from config import CHUNKING_CONFIG

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Orchestrates the complete Markdown document processing pipeline."""
    
    def __init__(self):
        """Initialize processor components."""
        self.markdown_loader = MarkdownLoader()
        self.chunker = TextChunker(
            max_chunk_size=CHUNKING_CONFIG["max_chunk_size"],
            chunk_overlap=CHUNKING_CONFIG["chunk_overlap"]
        )
        self.llm_client = LLMClient()
        self.formatter = ResponseFormatter()
        
        logger.info("Document processor initialized")
        logger.info(f"  Max chunk size: {CHUNKING_CONFIG['max_chunk_size']:,} chars")
        logger.info(f"  Chunk overlap: {CHUNKING_CONFIG['chunk_overlap']:,} chars")
    
    def process_single_markdown(
        self,
        md_data: Dict,
        analysis_prompt: str,
        system_prompt: Optional[str] = None
    ) -> Dict:
        """Process a single Markdown document."""
        
        filename = md_data['filename']
        text = md_data['text']
        metadata = md_data['metadata']
        relative_path = md_data.get('relative_path', filename)
        subfolder = md_data.get('subfolder', None)
        
        logger.info(f"\n{'='*70}")
        logger.info(f"Processing: {relative_path}")
        logger.info(f"{'='*70}")
        logger.info(f"File size: {metadata.get('file_size_mb', 0):.2f} MB")
        logger.info(f"Characters: {metadata.get('char_count', len(text)):,}")
        logger.info(f"Lines: {metadata.get('line_count', 'N/A')}")
        
        try:
            # Step 1: Chunk the text
            logger.info("Step 1/3: Chunking text...")
            chunks = self.chunker.chunk_text(text, metadata)
            logger.info(f"  ✓ Created {len(chunks)} chunk(s)")
            
            # Step 2: Analyze each chunk
            logger.info("Step 2/3: Analyzing with LLM...")
            chunk_results = self.llm_client.analyze_chunks(
                prompt=analysis_prompt,
                chunks=chunks,
                system_prompt=system_prompt
            )
            
            successful_chunks = sum(1 for r in chunk_results if r is not None)
            logger.info(f"  ✓ Analyzed {successful_chunks}/{len(chunks)} chunks")
            
            if successful_chunks == 0:
                raise Exception("All chunks failed to process")
            
            # Step 3: Consolidate results
            logger.info("Step 3/3: Consolidating results...")
            consolidated_summary = self.formatter.consolidate_chunks(
                chunk_results,
                filename
            )
            logger.info(f"  ✓ Summary length: {len(consolidated_summary)} chars")
            
            result = {
                'filename': filename,
                'relative_path': relative_path,
                'subfolder': subfolder,
                'summary': consolidated_summary,
                'metadata': metadata,
                'chunks_processed': successful_chunks,
                'total_chunks': len(chunks),
                'processing_status': 'success'
            }
            
            logger.info(f"✓ Successfully processed: {filename}")
            return result
            
        except Exception as e:
            logger.error(f"✗ Error processing {filename}: {e}")
            
            return {
                'filename': filename,
                'relative_path': relative_path,
                'subfolder': subfolder,
                'summary': f"❌ **Processing Error**\n\n{str(e)}",
                'metadata': metadata,
                'chunks_processed': 0,
                'total_chunks': 0,
                'processing_status': 'failed',
                'error': str(e)
            }
    
    def process_all_markdown_files(
        self,
        md_directory: Path,
        analysis_prompt: str,
        system_prompt: Optional[str] = None,
        recursive: bool = True
    ) -> List[Dict]:
        """Process all Markdown files in a directory."""
        
        logger.info(f"\n{'='*70}")
        logger.info("BATCH PROCESSING STARTED")
        logger.info(f"{'='*70}")
        logger.info(f"Source directory: {md_directory}")
        logger.info(f"Recursive mode: {'Enabled' if recursive else 'Disabled'}")
        logger.info(f"{'='*70}\n")
        
        # Load all Markdown files
        logger.info("Loading Markdown files...")
        md_documents = self.markdown_loader.load_all_markdown_files(
            md_directory, 
            recursive=recursive
        )
        
        if not md_documents:
            logger.error("❌ No Markdown documents loaded")
            return []
        
        logger.info(f"\n{'='*70}")
        logger.info(f"Loaded {len(md_documents)} Markdown document(s)")
        logger.info(f"{'='*70}\n")
        
        # Process each file
        all_summaries = []
        
        for idx, md_data in enumerate(md_documents, 1):
            logger.info(f"\n{'#'*70}")
            logger.info(f"DOCUMENT {idx}/{len(md_documents)}")
            logger.info(f"{'#'*70}")
            
            summary_dict = self.process_single_markdown(
                md_data,
                analysis_prompt,
                system_prompt
            )
            
            all_summaries.append(summary_dict)
            logger.info(f"Current summaries in list: {len(all_summaries)}")
        
        logger.info(f"\n{'='*70}")
        logger.info("BATCH PROCESSING COMPLETED")
        logger.info(f"{'='*70}")
        logger.info(f"Files processed: {len(md_documents)}")
        logger.info(f"Summaries collected: {len(all_summaries)}")
        
        if len(all_summaries) != len(md_documents):
            logger.error(
                f"❌ SUMMARY COLLECTION ERROR!\n"
                f"   Processed {len(md_documents)} files\n"
                f"   But only collected {len(all_summaries)} summaries"
            )
        else:
            logger.info(f"✓ All {len(all_summaries)} summaries collected")
        
        logger.info(f"{'='*70}\n")
        
        return all_summaries