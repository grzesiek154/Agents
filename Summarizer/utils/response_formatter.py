"""
Response formatting module.
Handles consolidation and formatting of LLM responses into final output.
FIXED: Ensures all summaries are included in output, not just the last one.
"""

import logging
import json
from typing import List, Dict
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


class ResponseFormatter:
    """Formats and consolidates analysis results into structured output."""
    
    @staticmethod
    def consolidate_chunks(chunk_results: List[str], filename: str) -> str:
        """
        Consolidate multiple chunk analyses into single document summary.
        
        Args:
            chunk_results: List of analysis results from chunks
            filename: Source PDF filename
            
        Returns:
            Consolidated summary text
        """
        if not chunk_results or all(r is None for r in chunk_results):
            return "⚠️ Analysis failed - no results generated"
        
        # Filter out None results
        valid_results = [r for r in chunk_results if r]
        
        if not valid_results:
            return "⚠️ Analysis failed - no valid results"
        
        if len(valid_results) == 1:
            return valid_results[0]
        
        # For multiple chunks, consolidate intelligently
        logger.info(f"Consolidating {len(valid_results)} chunk results for {filename}")
        
        consolidated = "### Content Analysis\n\n"
        
        for idx, result in enumerate(valid_results, 1):
            consolidated += f"**Part {idx}:**\n\n{result}\n\n"
        
        return consolidated
    
    @staticmethod
    def format_markdown_output(pdf_summaries: List[Dict]) -> str:
        """
        Format all PDF summaries into single Markdown document.
        FIXED: Properly accumulates all summaries instead of overwriting.
        
        Args:
            pdf_summaries: List of summary dictionaries
            
        Returns:
            Formatted Markdown string
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        logger.info(f"Formatting {len(pdf_summaries)} summaries into Markdown")
        
        # Group summaries by subfolder
        grouped = {}
        for summary in pdf_summaries:
            folder = summary.get('subfolder', None)
            if folder is None or folder == '':
                folder = 'root'
            
            if folder not in grouped:
                grouped[folder] = []
            grouped[folder].append(summary)
        
        logger.info(f"Grouped into {len(grouped)} folders: {list(grouped.keys())}")
        
        # Start building output - IMPORTANT: Use string concatenation properly
        output_lines = []
        
        # Header
        output_lines.append(f"# 📚 Course Content Analysis\n")
        output_lines.append(f"**Generated:** {timestamp}  ")
        output_lines.append(f"**Total Documents:** {len(pdf_summaries)}  ")
        output_lines.append(f"**Folders Processed:** {len(grouped)}\n")
        output_lines.append("---\n")
        
        # Table of Contents
        output_lines.append("## 📋 Table of Contents\n")
        
        doc_counter = 0
        for folder in sorted(grouped.keys()):
            folder_display = folder if folder != 'root' else '📁 Root'
            output_lines.append(f"\n### {folder_display} ({len(grouped[folder])} documents)\n")
            
            for summary in grouped[folder]:
                doc_counter += 1
                filename = summary['filename']
                output_lines.append(f"{doc_counter}. [{filename}](#document-{doc_counter})\n")
        
        output_lines.append("\n---\n\n")
        
        # Detailed summaries grouped by folder
        doc_counter = 0
        for folder in sorted(grouped.keys()):
            folder_display = folder if folder != 'root' else '📁 Root Directory'
            
            output_lines.append(f"# 📂 Folder: {folder_display}\n\n")
            
            for summary in grouped[folder]:
                doc_counter += 1
                filename = summary['filename']
                content = summary.get('summary', '⚠️ No summary available')
                metadata = summary.get('metadata', {})
                relative_path = summary.get('relative_path', filename)
                
                # Add anchor for TOC linking
                output_lines.append(f'<a name="document-{doc_counter}"></a>\n')
                output_lines.append(f"## 📄 Document {doc_counter}: {filename}\n\n")
                output_lines.append(f"**Path:** `{relative_path}`  \n")
                output_lines.append(f"**Pages:** {metadata.get('page_count', 'N/A')}  \n")
                output_lines.append(f"**Size:** {metadata.get('file_size_mb', 0):.2f} MB\n\n")
                output_lines.append(f"{content}\n\n")
                output_lines.append("---\n\n")
                
                logger.debug(f"Added document {doc_counter}: {filename} ({len(content)} chars)")
        
        # Join all lines into final output
        final_output = ''.join(output_lines)
        
        logger.info(f"Final output length: {len(final_output)} characters")
        logger.info(f"Total documents in output: {doc_counter}")
        
        return final_output
    
    @staticmethod
    def format_json_output(pdf_summaries: List[Dict]) -> str:
        """
        Format all PDF summaries into JSON structure.
        
        Args:
            pdf_summaries: List of summary dictionaries
            
        Returns:
            JSON string
        """
        logger.info(f"Formatting {len(pdf_summaries)} summaries into JSON")
        
        # Group by folder
        grouped = {}
        for summary in pdf_summaries:
            folder = summary.get('subfolder', 'root')
            if folder not in grouped:
                grouped[folder] = []
            grouped[folder].append(summary)
        
        output_data = {
            'generated_at': datetime.now().isoformat(),
            'total_documents': len(pdf_summaries),
            'total_folders': len(grouped),
            'folders': list(grouped.keys()),
            'summaries_by_folder': grouped,
            'summaries': pdf_summaries  # Keep flat list too
        }
        
        json_output = json.dumps(output_data, indent=2, ensure_ascii=False)
        logger.info(f"JSON output length: {len(json_output)} characters")
        
        return json_output
    
    @staticmethod
    def save_output(content: str, output_path: Path, format_type: str = "markdown"):
        """
        Save formatted content to file.
        FIXED: Added verification that content was written.
        
        Args:
            content: Formatted content string
            output_path: Path to save file
            format_type: Output format ('markdown' or 'json')
        """
        try:
            logger.info(f"Saving output to: {output_path}")
            logger.info(f"Content length: {len(content)} characters")
            
            # Ensure output directory exists
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Adjust extension based on format
            if format_type == "json" and output_path.suffix != ".json":
                output_path = output_path.with_suffix(".json")
            
            # Write to file with explicit encoding
            with open(output_path, 'w', encoding='utf-8') as f:
                chars_written = f.write(content)
            
            # Verify the write
            if not output_path.exists():
                raise IOError(f"File was not created: {output_path}")
            
            actual_size = output_path.stat().st_size
            logger.info(f"✓ Output saved successfully")
            logger.info(f"  Characters written: {chars_written}")
            logger.info(f"  File size: {actual_size / 1024:.2f} KB")
            logger.info(f"  Location: {output_path}")
            
            # Verify content by reading back
            with open(output_path, 'r', encoding='utf-8') as f:
                read_back = f.read()
            
            if len(read_back) != len(content):
                logger.warning(f"⚠️  Size mismatch: wrote {len(content)}, read {len(read_back)}")
            else:
                logger.info(f"✓ Content verified - file integrity confirmed")
            
        except Exception as e:
            logger.error(f"❌ Failed to save output: {e}")
            raise