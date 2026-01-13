"""
WordPress Publishing Module

This module handles publishing blog articles to WordPress.
"""

import os
import logging
import base64
from typing import Dict, Optional
from datetime import datetime

try:
    import requests
except ImportError:
    requests = None

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WordPressPublisher:
    """Publishes articles to WordPress."""
    
    def __init__(self, site_url: str, username: Optional[str] = None, 
                 password: Optional[str] = None, app_password: Optional[str] = None):
        """
        Initialize WordPress publisher.
        
        Args:
            site_url: WordPress site URL (e.g., https://example.com)
            username: WordPress username
            password: WordPress password (or app password)
            app_password: WordPress application password (preferred)
        """
        self.site_url = site_url.rstrip('/')
        self.username = username or os.getenv('WORDPRESS_USERNAME')
        self.password = app_password or password or os.getenv('WORDPRESS_PASSWORD')
        
        if not self.username or not self.password:
            logger.warning("WordPress credentials not fully configured")
        
        self.api_url = f"{self.site_url}/wp-json/wp/v2"
        logger.info(f"WordPress publisher initialized for {self.site_url}")
    
    def publish_article(self, blog_article: Dict, status: str = "draft") -> Optional[Dict]:
        """
        Publish a blog article to WordPress.
        
        Args:
            blog_article: Dictionary containing blog article data
            status: Post status ("draft", "publish", "pending")
            
        Returns:
            Dictionary with published post data including URL, or None if failed
        """
        try:
            if not requests:
                logger.error("requests library not available")
                return None
            
            # Prepare authentication
            credentials = f"{self.username}:{self.password}"
            token = base64.b64encode(credentials.encode()).decode('utf-8')
            headers = {
                'Authorization': f'Basic {token}',
                'Content-Type': 'application/json'
            }
            
            # Prepare post data
            post_data = {
                'title': blog_article.get('title', 'Untitled'),
                'content': blog_article.get('content', ''),
                'status': status,
                'excerpt': blog_article.get('excerpt', ''),
                'date': datetime.now().isoformat()
            }
            
            # Add categories and tags if provided
            if 'categories' in blog_article:
                post_data['categories'] = blog_article['categories']
            if 'tags' in blog_article:
                post_data['tags'] = blog_article['tags']
            
            # Add custom fields for original post reference
            if 'original_post_url' in blog_article:
                post_data['meta'] = {
                    'original_linkedin_post': blog_article['original_post_url']
                }
            
            # Publish to WordPress
            response = requests.post(
                f"{self.api_url}/posts",
                headers=headers,
                json=post_data,
                timeout=30
            )
            
            if response.status_code == 201:
                post_data = response.json()
                published_post = {
                    'id': post_data.get('id'),
                    'title': post_data.get('title', {}).get('rendered', ''),
                    'url': post_data.get('link', ''),
                    'edit_url': post_data.get('_links', {}).get('self', [{}])[0].get('href', ''),
                    'status': post_data.get('status', ''),
                    'date': post_data.get('date', '')
                }
                logger.info(f"Successfully published article: {published_post['url']}")
                return published_post
            else:
                logger.error(f"Failed to publish article: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error publishing article: {e}")
            return None
    
    def update_article(self, post_id: int, blog_article: Dict) -> Optional[Dict]:
        """
        Update an existing WordPress post.
        
        Args:
            post_id: WordPress post ID
            blog_article: Updated blog article data
            
        Returns:
            Updated post data or None if failed
        """
        try:
            if not requests:
                logger.error("requests library not available")
                return None
            
            credentials = f"{self.username}:{self.password}"
            token = base64.b64encode(credentials.encode()).decode('utf-8')
            headers = {
                'Authorization': f'Basic {token}',
                'Content-Type': 'application/json'
            }
            
            post_data = {
                'title': blog_article.get('title', ''),
                'content': blog_article.get('content', ''),
                'excerpt': blog_article.get('excerpt', '')
            }
            
            response = requests.post(
                f"{self.api_url}/posts/{post_id}",
                headers=headers,
                json=post_data,
                timeout=30
            )
            
            if response.status_code == 200:
                logger.info(f"Successfully updated article {post_id}")
                return response.json()
            else:
                logger.error(f"Failed to update article: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error updating article: {e}")
            return None
    
    def get_categories(self) -> list:
        """Get available WordPress categories."""
        try:
            if not requests:
                return []
            
            credentials = f"{self.username}:{self.password}"
            token = base64.b64encode(credentials.encode()).decode('utf-8')
            headers = {'Authorization': f'Basic {token}'}
            
            response = requests.get(
                f"{self.api_url}/categories",
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            logger.error(f"Error fetching categories: {e}")
            return []


def publish_to_wordpress(blog_article: Dict, site_url: str, 
                        username: str = None, password: str = None,
                        status: str = "draft") -> Optional[Dict]:
    """
    Convenience function to publish an article to WordPress.
    
    Args:
        blog_article: Blog article dictionary
        site_url: WordPress site URL
        username: WordPress username
        password: WordPress password
        status: Post status
        
    Returns:
        Published post data or None
    """
    publisher = WordPressPublisher(site_url, username, password)
    return publisher.publish_article(blog_article, status)
