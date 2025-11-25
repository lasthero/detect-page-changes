import smtplib
import ssl
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart
from .config import EMAIL_CONFIG
import logging

logger = logging.getLogger(__name__)

class EmailSender:
    def __init__(self):
        self.config = EMAIL_CONFIG
    
    def send_notification(self, url, changes_detected=False, error=None):
        """Send email notification for webpage changes or errors"""
        
        if not self.config['sender_email'] or not self.config['sender_password']:
            logger.error("Email credentials not configured")
            return False
        
        try:
            message = MimeMultipart("alternative")
            message["Subject"] = self._create_subject(url, changes_detected, error)
            message["From"] = self.config['sender_email']
            message["To"] = ", ".join(self.config['receiver_emails'])
            
            # Create HTML content
            html_content = self._create_html_content(url, changes_detected, error)
            message.attach(MimeText(html_content, "html"))
            
            # Send email
            context = ssl.create_default_context()
            with smtplib.SMTP(self.config['smtp_server'], self.config['smtp_port']) as server:
                server.starttls(context=context)
                server.login(self.config['sender_email'], self.config['sender_password'])
                server.sendmail(
                    self.config['sender_email'], 
                    self.config['receiver_emails'], 
                    message.as_string()
                )
            
            logger.info(f"Notification sent for {url}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False
    
    def _create_subject(self, url, changes_detected, error):
        if error:
            return f"🚨 Monitor Error: {url}"
        elif changes_detected:
            return f"📢 Page Changed: {url}"
        else:
            return f"✅ Monitor Check: {url}"
    
    def _create_html_content(self, url, changes_detected, error):
        if error:
            return f"""
            <h2>Monitor Error</h2>
            <p><strong>URL:</strong> {url}</p>
            <p><strong>Error:</strong> {error}</p>
            <p><em>Check the monitor logs for details.</em></p>
            """
        elif changes_detected:
            return f"""
            <h2>Webpage Change Detected!</h2>
            <p><strong>URL:</strong> <a href="{url}">{url}</a></p>
            <p>The webpage content has changed since the last check.</p>
            <p><em>Automated notification from Webpage Monitor</em></p>
            """
        else:
            return f"""
            <h2>Monitor Check Completed</h2>
            <p><strong>URL:</strong> <a href="{url}">{url}</a></p>
            <p>No changes detected at this time.</p>
            <p><em>Regular check from Webpage Monitor</em></p>
            """