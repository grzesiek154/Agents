"""
Markdown file loader module.
Handles loading and reading Markdown files with metadata extraction.
"""

import logging
from pathlib import Path
from typing import Optional, Dict, List

logger = logging.getLogger(__name__)


class MarkdownLoader:
    """Loads and processes Markdown files."""
    
    @staticmethod
    def extract_text(md_path: Path) -> Optional[Dict[str, any]]:
        """
        Extract text from a Markdown file.
        
        Args:
            md_path: Path to the Markdown file
            
        Returns:
            Dictionary with text and metadata, or None if failed
        """
        try:
            logger.info(f"Reading: {md_path.name}")
            
            # Read file with UTF-8 encoding
            with open(md_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if not content.strip():
                logger.error(f"Empty file: {md_path.name}")
                return None
            
            # Extract metadata
            metadata = {
                'filename': md_path.name,
                'full_path': str(md_path),
                'file_size_mb': md_path.stat().st_size / (1024 * 1024),
                'char_count': len(content),
                'line_count': content.count('\n') + 1,
            }
            
            logger.info(
                f"Successfully loaded {len(content):,} characters "
                f"({metadata['line_count']} lines)"
            )
            
            return {
                'filename': metadata['filename'],
                'full_path': metadata['full_path'],
                'text': content,
                'metadata': metadata,
            }
            
        except UnicodeDecodeError as e:
            logger.error(f"Encoding error in {md_path.name}: {e}")
            # Try with different encoding
            try:
                with open(md_path, 'r', encoding='latin-1') as f:
                    content = f.read()
                logger.info(f"Successfully read with latin-1 encoding")
                return {
                    'filename': md_path.name,
                    'full_path': str(md_path),
                    'text': content,
                    'metadata': {'filename': md_path.name},
                }
            except:
                return None
                
        except Exception as e:
            logger.error(f"Error reading {md_path}: {e}")
            return None
    
    @staticmethod
    def find_markdown_files_recursive(directory: Path) -> List[Path]:
        """
        Manually find all Markdown files recursively.
        
        Args:
            directory: Root directory to search
            
        Returns:
            List of Path objects pointing to .md files
        """
        md_files = []
        
        try:
            items = list(directory.iterdir())
            
            for item in items:
                if item.is_file() and item.suffix.lower() == '.md':
                    md_files.append(item)
                    logger.debug(f"Found: {item.relative_to(directory)}")
                    
                elif item.is_dir():
                    # Recurse into subdirectory
                    sub_files = MarkdownLoader.find_markdown_files_recursive(item)
                    md_files.extend(sub_files)
                    
        except PermissionError as e:
            logger.warning(f"Permission denied: {directory}")
        except Exception as e:
            logger.error(f"Error scanning {directory}: {e}")
        
        return md_files
    
    @staticmethod
    def load_all_markdown_files(directory: Path, recursive: bool = True) -> List[Dict]:
        """
        Load all Markdown files from a directory.
        
        Args:
            directory: Path to directory containing Markdown files
            recursive: If True, search in subdirectories too
            
        Returns:
            List of extracted Markdown data dictionaries
        """
        logger.info(f"\n{'='*70}")
        logger.info(f"Scanning for Markdown files in: {directory}")
        logger.info(f"Recursive mode: {recursive}")
        logger.info(f"{'='*70}")
        
        # Find all Markdown files
        if recursive:
            logger.info("Using recursive search...")
            md_files = MarkdownLoader.find_markdown_files_recursive(directory)
        else:
            logger.info("Searching immediate directory only...")
            md_files = [f for f in directory.iterdir() 
                       if f.is_file() and f.suffix.lower() == '.md']
        
        # Sort for consistent ordering
        md_files = sorted(md_files)
        
        logger.info(f"\n✓ Found {len(md_files)} Markdown file(s)")
        
        if not md_files:
            logger.warning(f"❌ No Markdown files found in {directory}")
            return []
        
        # Group by folder for display
        logger.info("\nMarkdown files by folder:")
        subfolders = {}
        for md_path in md_files:
            try:
                rel_path = md_path.relative_to(directory)
                subfolder = str(rel_path.parent).replace('\\', '/') if rel_path.parent != Path('.') else "root"
            except ValueError:
                subfolder = "unknown"
            
            if subfolder not in subfolders:
                subfolders[subfolder] = []
            subfolders[subfolder].append(md_path.name)
        
        for folder in sorted(subfolders.keys()):
            files = subfolders[folder]
            logger.info(f"  📁 {folder}/ → {len(files)} file(s)")
            for file in sorted(files)[:3]:
                logger.info(f"     - {file}")
            if len(files) > 3:
                logger.info(f"     ... and {len(files) - 3} more")
        
        logger.info(f"\n{'='*70}")
        logger.info(f"Loading content from {len(md_files)} files...")
        logger.info(f"{'='*70}\n")
        
        # Load all files
        results = []
        
        for idx, md_path in enumerate(md_files, 1):
            logger.info(f"[{idx}/{len(md_files)}] {md_path.name}")
            
            extracted_data = MarkdownLoader.extract_text(md_path)
            
            if extracted_data:
                # Add relative path info
                try:
                    rel_path = md_path.relative_to(directory)
                    extracted_data['relative_path'] = str(rel_path).replace('\\', '/')
                    extracted_data['subfolder'] = str(rel_path.parent).replace('\\', '/') if rel_path.parent != Path('.') else None
                except ValueError:
                    extracted_data['relative_path'] = md_path.name
                    extracted_data['subfolder'] = None
                
                results.append(extracted_data)
                logger.info(f"  ✓ Loaded ({len(results)} total)")
            else:
                logger.error(f"  ✗ Failed")
        
        logger.info(f"\n{'='*70}")
        logger.info(f"Loading Complete: {len(results)}/{len(md_files)} successful")
        logger.info(f"{'='*70}\n")
        
        return results