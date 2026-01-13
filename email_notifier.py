"""
Email Notification Module

This module sends email notifications with published article URLs.
"""

import os
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict, Optional

try:
    import sendgrid
    from sendgrid.helpers.mail import Mail
    SENDGRID_AVAILABLE = True
except ImportError:
    SENDGRID_AVAILABLE = False

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmailNotifier:
    """Sends email notifications."""
    
    def __init__(self, provider: str = "smtp", **kwargs):
        """
        Initialize email notifier.
        
        Args:
            provider: Email provider ("smtp" or "sendgrid")
            **kwargs: Provider-specific configuration
        """
        self.provider = provider.lower()
        
        if self.provider == "smtp":
            self.smtp_server = kwargs.get('smtp_server') or os.getenv('SMTP_SERVER', 'smtp.gmail.com')
            self.smtp_port = kwargs.get('smtp_port') or int(os.getenv('SMTP_PORT', '587'))
            self.smtp_username = kwargs.get('smtp_username') or os.getenv('SMTP_USERNAME')
            self.smtp_password = kwargs.get('smtp_password') or os.getenv('SMTP_PASSWORD')
            logger.info(f"SMTP notifier initialized: {self.smtp_server}:{self.smtp_port}")
        
        elif self.provider == "sendgrid":
            self.sendgrid_api_key = kwargs.get('sendgrid_api_key') or os.getenv('SENDGRID_API_KEY')
            if SENDGRID_AVAILABLE and self.sendgrid_api_key:
                self.sg = sendgrid.SendGridAPIClient(api_key=self.sendgrid_api_key)
                logger.info("SendGrid notifier initialized")
            else:
                logger.warning("SendGrid not available or API key missing")
        
        self.from_email = kwargs.get('from_email') or os.getenv('FROM_EMAIL')
        self.to_email = kwargs.get('to_email') or os.getenv('TO_EMAIL')
    
    def send_notification(self, published_posts: List[Dict], 
                         subject: Optional[str] = None) -> bool:
        """
        Send email notification with published article URLs.
        
        Args:
            published_posts: List of published post dictionaries with URLs
            subject: Email subject (optional)
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            if not published_posts:
                logger.warning("No published posts to notify about")
                return False
            
            if not self.to_email:
                logger.error("Recipient email not configured")
                return False
            
            # Create email content
            email_subject = subject or f"New Blog Articles Published ({len(published_posts)})"
            email_body = self._create_email_body(published_posts)
            
            if self.provider == "smtp":
                return self._send_via_smtp(email_subject, email_body)
            elif self.provider == "sendgrid":
                return self._send_via_sendgrid(email_subject, email_body)
            else:
                logger.error(f"Unknown email provider: {self.provider}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending notification: {e}")
            return False
    
    def _create_email_body(self, published_posts: List[Dict]) -> str:
        """Create email body with article URLs."""
        body = f"""
Hello,

The following {len(published_posts)} article(s) have been published to your WordPress blog:

"""
        for i, post in enumerate(published_posts, 1):
            title = post.get('title', 'Untitled')
            url = post.get('url', '')
            edit_url = post.get('edit_url', '')
            status = post.get('status', 'unknown')
            
            body += f"{i}. {title}\n"
            body += f"   URL: {url}\n"
            if edit_url:
                body += f"   Edit: {edit_url}\n"
            body += f"   Status: {status}\n\n"
        
        body += """
Please review these articles and make any necessary corrections.

This is an automated notification from the LinkedIn to WordPress automation system.
"""
        return body
    
    def _send_via_smtp(self, subject: str, body: str) -> bool:
        """Send email via SMTP."""
        try:
            if not self.from_email or not self.smtp_username or not self.smtp_password:
                logger.error("SMTP credentials not fully configured")
                return False
            
            msg = MIMEMultipart()
            msg['From'] = self.from_email
            msg['To'] = self.to_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.smtp_username, self.smtp_password)
            text = msg.as_string()
            server.sendmail(self.from_email, self.to_email, text)
            server.quit()
            
            logger.info(f"Email notification sent via SMTP to {self.to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending email via SMTP: {e}")
            return False
    
    def _send_via_sendgrid(self, subject: str, body: str) -> bool:
        """Send email via SendGrid."""
        try:
            if not SENDGRID_AVAILABLE or not hasattr(self, 'sg'):
                logger.error("SendGrid not available")
                return False
            
            if not self.from_email:
                logger.error("From email not configured")
                return False
            
            message = Mail(
                from_email=self.from_email,
                to_emails=self.to_email,
                subject=subject,
                plain_text_content=body
            )
            
            response = self.sg.send(message)
            
            if response.status_code == 202:
                logger.info(f"Email notification sent via SendGrid to {self.to_email}")
                return True
            else:
                logger.error(f"SendGrid error: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending email via SendGrid: {e}")
            return False


def send_notification(published_posts: List[Dict], to_email: str,
                     provider: str = "smtp", **kwargs) -> bool:
    """
    Convenience function to send email notification.
    
    Args:
        published_posts: List of published post dictionaries
        to_email: Recipient email address
        provider: Email provider
        **kwargs: Additional provider configuration
        
    Returns:
        True if sent successfully
    """
    notifier = EmailNotifier(provider=provider, to_email=to_email, **kwargs)
    return notifier.send_notification(published_posts)
