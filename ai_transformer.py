"""
AI Content Transformation Module

This module transforms LinkedIn post content into blog articles using AI.
"""

import os
import logging
from typing import Dict, Optional

try:
    import openai
except ImportError:
    openai = None

try:
    import anthropic
except ImportError:
    anthropic = None

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AITransformer:
    """Transforms content using AI services."""
    
    def __init__(self, provider: str = "openai", api_key: Optional[str] = None):
        """
        Initialize AI transformer.
        
        Args:
            provider: AI provider ("openai" or "anthropic")
            api_key: API key for the AI service
        """
        self.provider = provider.lower()
        self.api_key = api_key or os.getenv('OPENAI_API_KEY') or os.getenv('ANTHROPIC_API_KEY')
        
        if self.provider == "openai" and openai:
            if self.api_key:
                openai.api_key = self.api_key
                logger.info("OpenAI client initialized")
            else:
                logger.warning("OpenAI API key not provided")
        elif self.provider == "anthropic" and anthropic:
            if self.api_key:
                self.client = anthropic.Anthropic(api_key=self.api_key)
                logger.info("Anthropic client initialized")
            else:
                logger.warning("Anthropic API key not provided")
        else:
            logger.warning(f"AI provider {provider} not available")
    
    def transform_to_blog(self, post_content: Dict) -> Optional[Dict]:
        """
        Transform LinkedIn post content into a blog article.
        
        Args:
            post_content: Dictionary containing post data
            
        Returns:
            Dictionary with transformed blog article or None
        """
        try:
            original_text = post_content.get('text', '')
            if not original_text:
                logger.error("No text content found in post")
                return None
            
            # Create prompt for transformation
            prompt = self._create_transformation_prompt(original_text)
            
            # Call AI service
            transformed_content = self._call_ai_service(prompt)
            
            if transformed_content:
                blog_article = {
                    'title': self._extract_title(transformed_content),
                    'content': transformed_content,
                    'excerpt': self._create_excerpt(transformed_content),
                    'original_post_url': post_content.get('url', ''),
                    'original_author': post_content.get('author', ''),
                    'transformation_date': post_content.get('timestamp', '')
                }
                logger.info("Successfully transformed post to blog article")
                return blog_article
            else:
                logger.error("Failed to transform content")
                return None
                
        except Exception as e:
            logger.error(f"Error transforming content: {e}")
            return None
    
    def _create_transformation_prompt(self, original_text: str) -> str:
        """Create prompt for AI transformation."""
        prompt = f"""Transform the following LinkedIn post into a well-structured blog article. 
The article should be:
- Professional and engaging
- Well-formatted with proper headings and paragraphs
- Expanded with relevant context and insights
- Suitable for a professional blog audience
- Include an engaging title

Original LinkedIn post:
{original_text}

Please provide the transformed blog article with a clear title and well-structured content."""
        return prompt
    
    def _call_ai_service(self, prompt: str) -> Optional[str]:
        """Call the AI service to transform content."""
        try:
            if self.provider == "openai" and openai:
                response = openai.ChatCompletion.create(
                    model="gpt-4",
                    messages=[
                        {"role": "system", "content": "You are a professional blog writer who transforms social media posts into engaging blog articles."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    max_tokens=2000
                )
                return response.choices[0].message.content.strip()
            
            elif self.provider == "anthropic" and anthropic and hasattr(self, 'client'):
                message = self.client.messages.create(
                    model="claude-3-sonnet-20240229",
                    max_tokens=2000,
                    messages=[
                        {"role": "user", "content": prompt}
                    ]
                )
                return message.content[0].text.strip()
            
            else:
                logger.error(f"AI service not available for provider: {self.provider}")
                return None
                
        except Exception as e:
            logger.error(f"Error calling AI service: {e}")
            return None
    
    def _extract_title(self, content: str) -> str:
        """Extract or generate title from content."""
        # Try to extract title from first line or generate one
        lines = content.split('\n')
        for line in lines[:5]:
            if line.strip() and len(line.strip()) < 100:
                # Likely a title
                return line.strip().replace('#', '').strip()
        return "Transformed Blog Article"
    
    def _create_excerpt(self, content: str, max_length: int = 150) -> str:
        """Create excerpt from content."""
        # Remove markdown headers
        text = content.replace('#', '').strip()
        # Get first paragraph or first max_length characters
        paragraphs = text.split('\n\n')
        if paragraphs:
            excerpt = paragraphs[0].strip()
            if len(excerpt) > max_length:
                excerpt = excerpt[:max_length] + "..."
            return excerpt
        return text[:max_length] + "..." if len(text) > max_length else text


def transform_post_to_blog(post_content: Dict, provider: str = "openai") -> Optional[Dict]:
    """
    Convenience function to transform a post to blog article.
    
    Args:
        post_content: Dictionary containing post data
        provider: AI provider to use
        
    Returns:
        Blog article dictionary or None
    """
    transformer = AITransformer(provider=provider)
    return transformer.transform_to_blog(post_content)
