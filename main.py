#!/usr/bin/env python3
"""
LinkedIn to WordPress Automation

Main script that orchestrates the automation workflow:
1. Retrieve LinkedIn posts
2. Transform to blog articles using AI
3. Publish to WordPress
4. Send email notifications
"""

import os
import sys
import logging
import argparse
from typing import List, Dict, Optional
from dotenv import load_dotenv

from linkedin_retriever import LinkedInRetriever
from ai_transformer import AITransformer
from wordpress_publisher import WordPressPublisher
from email_notifier import EmailNotifier

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('automation.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class AutomationOrchestrator:
    """Orchestrates the complete automation workflow."""
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize orchestrator with configuration.
        
        Args:
            config: Configuration dictionary (optional, uses env vars if not provided)
        """
        self.config = config or {}
        
        # Initialize components
        self.linkedin_retriever = LinkedInRetriever(
            email=self.config.get('linkedin_email'),
            password=self.config.get('linkedin_password')
        )
        
        self.ai_transformer = AITransformer(
            provider=self.config.get('ai_provider', 'openai'),
            api_key=self.config.get('ai_api_key')
        )
        
        self.wordpress_publisher = WordPressPublisher(
            site_url=self.config.get('wordpress_url'),
            username=self.config.get('wordpress_username'),
            password=self.config.get('wordpress_password')
        )
        
        self.email_notifier = EmailNotifier(
            provider=self.config.get('email_provider', 'smtp'),
            from_email=self.config.get('from_email'),
            to_email=self.config.get('to_email'),
            smtp_server=self.config.get('smtp_server'),
            smtp_port=self.config.get('smtp_port'),
            smtp_username=self.config.get('smtp_username'),
            smtp_password=self.config.get('smtp_password'),
            sendgrid_api_key=self.config.get('sendgrid_api_key')
        )
        
        logger.info("Automation orchestrator initialized")
    
    def process_linkedin_posts(self, post_urls: List[str], 
                              wordpress_status: str = "draft") -> Dict:
        """
        Process LinkedIn posts through the complete workflow.
        
        Args:
            post_urls: List of LinkedIn post URLs to process
            wordpress_status: WordPress post status ("draft", "publish", "pending")
            
        Returns:
            Dictionary with processing results
        """
        results = {
            'processed': 0,
            'published': 0,
            'failed': 0,
            'published_posts': []
        }
        
        logger.info(f"Starting processing of {len(post_urls)} LinkedIn posts")
        
        for post_url in post_urls:
            try:
                logger.info(f"Processing post: {post_url}")
                
                # Step 1: Retrieve LinkedIn post
                post_content = self.linkedin_retriever.get_post_content(post_url)
                if not post_content:
                    logger.error(f"Failed to retrieve post: {post_url}")
                    results['failed'] += 1
                    continue
                
                results['processed'] += 1
                
                # Step 2: Transform to blog article
                blog_article = self.ai_transformer.transform_to_blog(post_content)
                if not blog_article:
                    logger.error(f"Failed to transform post: {post_url}")
                    results['failed'] += 1
                    continue
                
                # Step 3: Publish to WordPress
                published_post = self.wordpress_publisher.publish_article(
                    blog_article, 
                    status=wordpress_status
                )
                if not published_post:
                    logger.error(f"Failed to publish article for post: {post_url}")
                    results['failed'] += 1
                    continue
                
                results['published'] += 1
                results['published_posts'].append(published_post)
                logger.info(f"Successfully published: {published_post['url']}")
                
            except Exception as e:
                logger.error(f"Error processing post {post_url}: {e}")
                results['failed'] += 1
        
        # Step 4: Send email notification
        if results['published_posts']:
            logger.info("Sending email notification")
            notification_sent = self.email_notifier.send_notification(
                results['published_posts']
            )
            if notification_sent:
                logger.info("Email notification sent successfully")
            else:
                logger.warning("Failed to send email notification")
        else:
            logger.info("No posts published, skipping email notification")
        
        logger.info(f"Processing complete: {results['processed']} processed, "
                   f"{results['published']} published, {results['failed']} failed")
        
        return results


def load_config_from_env() -> Dict:
    """Load configuration from environment variables."""
    return {
        'linkedin_email': os.getenv('LINKEDIN_EMAIL'),
        'linkedin_password': os.getenv('LINKEDIN_PASSWORD'),
        'ai_provider': os.getenv('AI_PROVIDER', 'openai'),
        'ai_api_key': os.getenv('OPENAI_API_KEY') or os.getenv('ANTHROPIC_API_KEY'),
        'wordpress_url': os.getenv('WORDPRESS_URL'),
        'wordpress_username': os.getenv('WORDPRESS_USERNAME'),
        'wordpress_password': os.getenv('WORDPRESS_PASSWORD'),
        'email_provider': os.getenv('EMAIL_PROVIDER', 'smtp'),
        'from_email': os.getenv('FROM_EMAIL'),
        'to_email': os.getenv('TO_EMAIL'),
        'smtp_server': os.getenv('SMTP_SERVER'),
        'smtp_port': os.getenv('SMTP_PORT'),
        'smtp_username': os.getenv('SMTP_USERNAME'),
        'smtp_password': os.getenv('SMTP_PASSWORD'),
        'sendgrid_api_key': os.getenv('SENDGRID_API_KEY')
    }


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='LinkedIn to WordPress Automation'
    )
    parser.add_argument(
        'post_urls',
        nargs='+',
        help='LinkedIn post URLs to process'
    )
    parser.add_argument(
        '--status',
        default='draft',
        choices=['draft', 'publish', 'pending'],
        help='WordPress post status (default: draft)'
    )
    parser.add_argument(
        '--config-file',
        help='Path to configuration file (JSON)'
    )
    
    args = parser.parse_args()
    
    # Load configuration
    if args.config_file:
        import json
        with open(args.config_file, 'r') as f:
            config = json.load(f)
    else:
        config = load_config_from_env()
    
    # Validate required configuration
    required_config = [
        'wordpress_url', 'wordpress_username', 'wordpress_password',
        'to_email'
    ]
    missing = [key for key in required_config if not config.get(key)]
    if missing:
        logger.error(f"Missing required configuration: {', '.join(missing)}")
        logger.error("Please set environment variables or provide config file")
        sys.exit(1)
    
    # Initialize orchestrator
    orchestrator = AutomationOrchestrator(config)
    
    # Process posts
    results = orchestrator.process_linkedin_posts(
        args.post_urls,
        wordpress_status=args.status
    )
    
    # Print summary
    print("\n" + "="*50)
    print("Processing Summary")
    print("="*50)
    print(f"Processed: {results['processed']}")
    print(f"Published: {results['published']}")
    print(f"Failed: {results['failed']}")
    
    if results['published_posts']:
        print("\nPublished Articles:")
        for post in results['published_posts']:
            print(f"  - {post['title']}: {post['url']}")
    
    # Exit with error code if any failures
    sys.exit(0 if results['failed'] == 0 else 1)


if __name__ == '__main__':
    main()
