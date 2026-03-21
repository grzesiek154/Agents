"""
Markdown Course Analyzer - Main Orchestrator
UPDATED: Processes Markdown (.md) files instead of PDFs.
"""

import logging
import re
from pathlib import Path

from config import (
    INPUT_DIR,
    OUTPUT_DIR,
    PROMPT_FILE,
    OUTPUT_FILE,
    OUTPUT_CONFIG
)
from utils import DocumentProcessor, ResponseFormatter

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('markdown_analyzer.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def load_prompt(prompt_path: Path) -> str:
    """Load analysis prompt from file."""
    try:
        with open(prompt_path, 'r', encoding='utf-8') as f:
            prompt = f.read()
        logger.info(f"✓ Loaded prompt from: {prompt_path}")
        logger.info(f"  Prompt length: {len(prompt)} characters")
        return prompt
    except FileNotFoundError:
        logger.error(f"❌ Prompt file not found: {prompt_path}")
        raise
    except Exception as e:
        logger.error(f"❌ Error loading prompt: {e}")
        raise


def validate_setup():
    """Validate that all required directories and files exist."""
    logger.info("\n" + "="*70)
    logger.info("VALIDATING SETUP")
    logger.info("="*70)
    
    if not INPUT_DIR.exists():
        raise FileNotFoundError(f"Input directory not found: {INPUT_DIR}")
    logger.info(f"✓ Input directory exists: {INPUT_DIR}")
    
    # Count Markdown files
    md_count = len(list(INPUT_DIR.rglob("*.md")))
    if md_count == 0:
        raise FileNotFoundError(f"No Markdown files found in: {INPUT_DIR}")
    logger.info(f"✓ Found {md_count} Markdown file(s) to process")
    
    if not PROMPT_FILE.exists():
        raise FileNotFoundError(f"Prompt file not found: {PROMPT_FILE}")
    logger.info(f"✓ Prompt file exists: {PROMPT_FILE}")
    
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    logger.info(f"✓ Output directory ready: {OUTPUT_DIR}")
    
    logger.info("="*70 + "\n")


def verify_summaries(summaries: list) -> dict:
    """Verify the summaries list contains valid data."""
    logger.info("\n" + "="*70)
    logger.info("VERIFICATION CHECKPOINT - SUMMARIES COLLECTED")
    logger.info("="*70)
    
    total = len(summaries)
    logger.info(f"Total summaries in list: {total}")
    
    if total == 0:
        logger.error("❌ No summaries in list!")
        return {'valid': False, 'total': 0}
    
    valid_count = 0
    for idx, summary in enumerate(summaries, 1):
        filename = summary.get('filename', 'UNKNOWN')
        summary_len = len(summary.get('summary', ''))
        status = summary.get('processing_status', 'unknown')
        
        logger.info(f"  [{idx}] {filename}: {summary_len} chars, status={status}")
        
        if status == 'success' and summary_len > 0:
            valid_count += 1
    
    logger.info(f"\nSummary status: ✓ Valid: {valid_count}")
    logger.info("="*70 + "\n")
    
    return {'valid': valid_count > 0, 'total': total, 'valid_count': valid_count}


def verify_formatted_output(output_content: str, expected_count: int) -> bool:
    """Verify the formatted output contains all expected documents."""
    logger.info("\n" + "="*70)
    logger.info("VERIFICATION CHECKPOINT - FORMATTED OUTPUT")
    logger.info("="*70)
    
    doc_headers = re.findall(r'## 📄 Document \d+:', output_content)
    logger.info(f"Expected documents: {expected_count}")
    logger.info(f"Document headers found: {len(doc_headers)}")
    
    if len(doc_headers) == expected_count:
        logger.info("✓ PASS: All documents present")
        logger.info("="*70 + "\n")
        return True
    else:
        logger.error(f"❌ FAIL: Expected {expected_count}, got {len(doc_headers)}")
        logger.info("="*70 + "\n")
        return False


def display_summary_statistics(summaries: list):
    """Display summary statistics."""
    logger.info("\n" + "="*70)
    logger.info("PROCESSING STATISTICS")
    logger.info("="*70)
    
    total = len(summaries)
    successful = sum(1 for s in summaries if s.get('processing_status') == 'success')
    
    logger.info(f"Total documents: {total}")
    logger.info(f"  ✓ Successfully processed: {successful}")
    
    # Group by folder
    folders = {}
    for summary in summaries:
        folder = summary.get('subfolder', 'root')
        folders[folder] = folders.get(folder, 0) + 1
    
    logger.info(f"\nDocuments by folder:")
    for folder, count in sorted(folders.items()):
        folder_display = folder if folder != 'root' else '📁 Root'
        logger.info(f"  {folder_display}: {count} document(s)")
    
    logger.info("="*70)


def main():
    """Main execution function."""
    try:
        logger.info("\n" + "="*70)
        logger.info("MARKDOWN COURSE ANALYZER")
        logger.info("Processing Markdown files with OpenAI GPT")
        logger.info("="*70 + "\n")
        
        # Validate setup
        validate_setup()
        
        # Load prompt
        logger.info("[1/4] Loading analysis prompt...")
        analysis_prompt = load_prompt(PROMPT_FILE)
        logger.info("✓ Prompt loaded\n")
        
        # Initialize processor
        logger.info("[2/4] Initializing document processor...")
        processor = DocumentProcessor()
        logger.info("✓ Processor initialized\n")
        
        # Process all Markdown files
        logger.info("[3/4] Processing Markdown documents...")
        logger.info("=" * 70)
        
        summaries = processor.process_all_markdown_files(
            md_directory=INPUT_DIR,
            analysis_prompt=analysis_prompt,
            system_prompt=(
                "You are an expert educational content analyst specializing in "
                "technical documentation and course materials."
            ),
            recursive=True
        )
        
        if not summaries:
            logger.error("❌ No summaries generated. Exiting.")
            return
        
        logger.info("\n✓ All documents processed\n")
        
        # Verify summaries
        verification = verify_summaries(summaries)
        if not verification['valid']:
            logger.error("❌ No valid summaries. Exiting.")
            return
        
        # Format output
        logger.info("[4/4] Generating final output...")
        format_type = OUTPUT_CONFIG["format"]
        
        if format_type == "markdown":
            output_content = ResponseFormatter.format_markdown_output(summaries)
        elif format_type == "json":
            output_content = ResponseFormatter.format_json_output(summaries)
        else:
            logger.error(f"❌ Unknown format: {format_type}")
            return
        
        logger.info(f"✓ Formatting complete")
        
        # Verify output
        if format_type == "markdown":
            verify_formatted_output(output_content, len(summaries))
        
        # Save output
        logger.info(f"Saving output to: {OUTPUT_FILE}")
        ResponseFormatter.save_output(
            content=output_content,
            output_path=OUTPUT_FILE,
            format_type=format_type
        )
        
        # Display statistics
        display_summary_statistics(summaries)
        
        # Final message
        logger.info("\n" + "="*70)
        logger.info("✓ PROCESSING COMPLETE!")
        logger.info("="*70)
        logger.info(f"\n📄 Output file: {OUTPUT_FILE}")
        logger.info(f"📊 Total documents: {len(summaries)}")
        logger.info(f"📝 Format: {format_type.upper()}")
        logger.info("\nYou can now review the analysis.")
        logger.info("="*70 + "\n")
        
    except FileNotFoundError as e:
        logger.error(f"\n❌ SETUP ERROR: {e}\n")
        return
    except KeyboardInterrupt:
        logger.warning("\n\n⚠️  Interrupted by user\n")
        return
    except Exception as e:
        logger.error(f"\n❌ FATAL ERROR: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()