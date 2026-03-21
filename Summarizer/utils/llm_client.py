"""
LLM client module for OpenAI API.
Isolated interface for all LLM interactions.
"""

import logging
import time
from typing import List, Dict, Optional
from openai import OpenAI, RateLimitError, APIError
from config import LLM_CONFIG, OPENAI_API_KEY, PROCESSING_CONFIG

logger = logging.getLogger(__name__)


class LLMClient:
    """
    Client for interacting with OpenAI API.
    Supports GPT-4, GPT-4 Turbo, and GPT-3.5 models.
    """
    
    def __init__(self):
        """Initialize the OpenAI client."""
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.model = LLM_CONFIG["model"]
        self.max_tokens = LLM_CONFIG["max_tokens"]
        self.temperature = LLM_CONFIG["temperature"]
        self.max_retries = PROCESSING_CONFIG["max_retries"]
        self.retry_delay = PROCESSING_CONFIG["retry_delay"]
        
        logger.info(f"Initialized OpenAI client with model: {self.model}")
    
    def analyze_text(
        self,
        prompt: str,
        text_content: str,
        system_prompt: Optional[str] = None,
        use_caching: bool = False  # Kept for API compatibility but not used
    ) -> Optional[str]:
        """
        Analyze text using OpenAI GPT models.
        
        Args:
            prompt: User prompt/instructions
            text_content: The text to analyze
            system_prompt: Optional system instructions
            use_caching: Ignored for OpenAI (kept for compatibility)
            
        Returns:
            Model's response text or None if failed
        """
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Calling OpenAI API (attempt {attempt + 1}/{self.max_retries})")
                
                # Construct messages
                messages = []
                
                # Add system message if provided
                if system_prompt:
                    messages.append({
                        "role": "system",
                        "content": system_prompt
                    })
                
                # Add user message with prompt and content
                user_message = f"{prompt}\n\n---\n\n{text_content}"
                messages.append({
                    "role": "user",
                    "content": user_message
                })
                
                # Make API call
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                )
                
                # Extract text from response
                result = response.choices[0].message.content
                
                # Log token usage
                usage = response.usage
                logger.info(
                    f"API call successful - "
                    f"Input tokens: {usage.prompt_tokens}, "
                    f"Output tokens: {usage.completion_tokens}, "
                    f"Total tokens: {usage.total_tokens}"
                )
                
                # Calculate approximate cost (for gpt-4o)
                if self.model == "gpt-4o":
                    input_cost = (usage.prompt_tokens / 1_000_000) * 2.50
                    output_cost = (usage.completion_tokens / 1_000_000) * 10.00
                    total_cost = input_cost + output_cost
                    logger.info(f"Estimated cost: ${total_cost:.4f}")
                
                return result
                
            except RateLimitError as e:
                logger.warning(f"Rate limit hit: {e}")
                if attempt < self.max_retries - 1:
                    wait_time = self.retry_delay * (2 ** attempt)
                    logger.info(f"Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                else:
                    logger.error("Max retries reached for rate limit")
                    return None
                    
            except APIError as e:
                logger.error(f"API error: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                else:
                    return None
                    
            except Exception as e:
                logger.error(f"Unexpected error: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                else:
                    return None
        
        return None
    
    def analyze_chunks(
        self,
        prompt: str,
        chunks: List[Dict],
        system_prompt: Optional[str] = None
    ) -> List[Optional[str]]:
        """
        Analyze multiple text chunks with the same prompt.
        
        Args:
            prompt: Analysis instructions
            chunks: List of chunk dictionaries
            system_prompt: Optional system instructions
            
        Returns:
            List of analysis results (one per chunk)
        """
        results = []
        total_cost = 0.0
        
        for chunk in chunks:
            logger.info(
                f"Processing chunk {chunk['chunk_index'] + 1}/{chunk['total_chunks']}"
            )
            
            result = self.analyze_text(
                prompt=prompt,
                text_content=chunk['text'],
                system_prompt=system_prompt,
                use_caching=False
            )
            
            results.append(result)
        
        return results
    
    def get_model_info(self) -> Dict[str, any]:
        """
        Get information about the current model configuration.
        
        Returns:
            Dictionary with model details
        """
        model_details = {
            "gpt-4o": {
                "name": "GPT-4o",
                "context_window": 128000,
                "input_cost_per_1m": 2.50,
                "output_cost_per_1m": 10.00,
                "description": "Most capable multimodal model, fastest GPT-4"
            },
            "gpt-4-turbo": {
                "name": "GPT-4 Turbo",
                "context_window": 128000,
                "input_cost_per_1m": 10.00,
                "output_cost_per_1m": 30.00,
                "description": "Latest GPT-4 Turbo with vision"
            },
            "gpt-4": {
                "name": "GPT-4",
                "context_window": 8192,
                "input_cost_per_1m": 30.00,
                "output_cost_per_1m": 60.00,
                "description": "Original GPT-4 model"
            },
            "gpt-3.5-turbo": {
                "name": "GPT-3.5 Turbo",
                "context_window": 16385,
                "input_cost_per_1m": 0.50,
                "output_cost_per_1m": 1.50,
                "description": "Fast and cost-effective model"
            }
        }
        
        return model_details.get(self.model, {
            "name": self.model,
            "context_window": "Unknown",
            "description": "Custom model"
        })