"""
Configuration settings for Markdown Course Analyzer.
Centralized configuration for paths, LLM settings, and processing limits.
UPDATED: Works with Markdown (.md) files instead of PDFs.
"""

import os
from pathlib import Path

# ============================================================================
# PATH CONFIGURATION
# ============================================================================

BASE_DIR = Path(__file__).parent

# Input: Your Markdown files location with subfolders (S0, S1, S2, etc.)
INPUT_DIR = Path(r"D:\Projects\AI Devs 3\AI Devs 3\Lekcje i zadania\Pure Lessons Files - EN")

# Output: Where to save the analysis results
OUTPUT_DIR = Path(r"D:\Projects\AI Devs 3\AI Devs 3\Lekcje i zadania\Analysis Output")

# Prompt: Keep in project folder
PROMPT_DIR = BASE_DIR / "prompt"

# Create directories
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
PROMPT_DIR.mkdir(parents=True, exist_ok=True)

# Validate input directory exists
if not INPUT_DIR.exists():
    raise FileNotFoundError(
        f"\n{'='*70}\n"
        f"ERROR: Input directory not found!\n"
        f"{'='*70}\n"
        f"Looking for: {INPUT_DIR}\n"
        f"{'='*70}\n"
    )

# File paths
PROMPT_FILE = PROMPT_DIR / "summary_prompt v1.md"
OUTPUT_FILE = OUTPUT_DIR / "course_summary.md"

# Display configuration
print(f"\n{'='*70}")
print("MARKDOWN COURSE ANALYZER - CONFIGURATION")
print(f"{'='*70}")
print(f"📂 Input MD files: {INPUT_DIR}")
print(f"📂 Output:         {OUTPUT_DIR}")
print(f"📂 Prompt:         {PROMPT_FILE}")
print(f"{'='*70}\n")

# ============================================================================
# LLM CONFIGURATION - OPENAI SETTINGS
# ============================================================================

LLM_CONFIG = {
    "provider": "openai",
    "model": "gpt-4o",  # gpt-4o, gpt-4-turbo, gpt-3.5-turbo
    "max_tokens": 4096,
    "temperature": 0.3,
}

# ============================================================================
# API CONFIGURATION
# ============================================================================

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise ValueError(
        f"\n{'='*70}\n"
        f"ERROR: OpenAI API key not found!\n"
        f"{'='*70}\n"
        f"Please set: set OPENAI_API_KEY=sk-proj-your-key-here\n"
        f"{'='*70}\n"
    )

# ============================================================================
# TEXT PROCESSING CONFIGURATION
# ============================================================================

CHUNKING_CONFIG = {
    "max_chunk_size": 100000,  # 100K characters per chunk
    "chunk_overlap": 500,
    "use_contextual_enrichment": True,
}

# ============================================================================
# MARKDOWN PROCESSING CONFIGURATION
# ============================================================================

MARKDOWN_CONFIG = {
    # Recursive scanning - search through all subdirectories
    "recursive": True,
    
    # File pattern for Markdown matching
    "file_pattern": "*.md",
    
    # Alternative patterns you might want:
    # "file_pattern": "**/*.md",  # Explicit recursive pattern
    # "file_pattern": "S*/*.md",   # Only S0, S1, S2, etc. folders
    
    # Maximum number of files to process (0 = no limit)
    "max_files": 0,
    
    # Skip files larger than this size (in MB, 0 = no limit)
    "max_file_size_mb": 0,
}

# ============================================================================
# OUTPUT CONFIGURATION
# ============================================================================

OUTPUT_CONFIG = {
    "format": "markdown",  # "markdown" or "json"
    "include_metadata": True,
    "section_separator": "\n---\n\n",
    "include_toc": True,
    "include_statistics": True,
    "group_by_folder": True,
}

# ============================================================================
# PROCESSING CONFIGURATION
# ============================================================================

PROCESSING_CONFIG = {
    "max_retries": 3,
    "retry_delay": 2,
    "enable_prompt_caching": False,
    "continue_on_error": True,
    "save_checkpoints": False,
}

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

LOGGING_CONFIG = {
    "level": "INFO",
    "log_file": BASE_DIR / "markdown_analyzer.log",
    "console_output": True,
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
}

# ============================================================================
# VALIDATION
# ============================================================================

def validate_config():
    """Validate configuration settings."""
    errors = []
    
    if not INPUT_DIR.exists():
        errors.append(f"Input directory does not exist: {INPUT_DIR}")
    
    # Check for Markdown files
    if INPUT_DIR.exists():
        md_count = len(list(INPUT_DIR.rglob("*.md") if MARKDOWN_CONFIG["recursive"] else INPUT_DIR.glob("*.md")))
        if md_count == 0:
            errors.append(f"No Markdown (.md) files found in: {INPUT_DIR}")
        else:
            print(f"✓ Found {md_count} Markdown file(s) to process")
    
    if not PROMPT_FILE.exists():
        errors.append(f"Prompt file does not exist: {PROMPT_FILE}")
    
    if not OPENAI_API_KEY:
        errors.append("OPENAI_API_KEY environment variable not set")
    
    if errors:
        error_msg = "\n".join(f"  - {err}" for err in errors)
        print(f"\n{'='*70}")
        print("⚠️  CONFIGURATION WARNINGS:")
        print(f"{'='*70}")
        print(error_msg)
        print(f"{'='*70}\n")
    
    return len(errors) == 0

# Validate on import
_config_valid = validate_config()

if _config_valid:
    print("✓ Configuration validated successfully\n")