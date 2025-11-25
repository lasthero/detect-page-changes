import requests
import hashlib
import json
import time
import logging
from datetime import datetime
from bs4 import BeautifulSoup
from .config import MONITOR_CONFIG
from .email_sender import EmailSender

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('monitor.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class WebpageMonitor:
    def __init__(self):
        self.config = MONITOR_CONFIG
        self.email_sender = EmailSender()
        self.state_file = 'monitor_state.json'
        self.load_state()
    
    def load_state(self):
        """Load previous monitoring state from file"""
        try:
            with open(self.state_file, 'r') as f:
                self.state = json.load(f)
        except FileNotFoundError:
            self.state = {}
    
    def save_state(self):
        """Save current monitoring state to file"""
        with open(self.state_file, 'w') as f:
            json.dump(self.state, f, indent=2)
    
    def get_page_hash(self, url):
        """Fetch webpage and return content hash"""
        try:
            headers = {'User-Agent': self.config['user_agent']}
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            # Use BeautifulSoup to get cleaner content (optional)
            soup = BeautifulSoup(response.text, 'html.parser')
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            text_content = soup.get_text()
            # Clean up whitespace
            cleaned_content = " ".join(text_content.split())
            
            return hashlib.sha256(cleaned_content.encode('utf-8')).hexdigest()
            
        except requests.RequestException as e:
            logger.error(f"Error fetching {url}: {e}")
            raise
    
    def check_url(self, url):
        """Check a single URL for changes"""
        try:
            current_hash = self.get_page_hash(url)
            previous_hash = self.state.get(url, {}).get('hash')
            
            if previous_hash is None:
                # First time checking this URL
                logger.info(f"Initial check for {url}")
                self.state[url] = {
                    'hash': current_hash,
                    'last_checked': datetime.now().isoformat(),
                    'last_changed': datetime.now().isoformat()
                }
                self.email_sender.send_notification(url, changes_detected=False)
                return False
                
            elif current_hash != previous_hash:
                # Change detected!
                logger.info(f"Change detected for {url}")
                self.state[url] = {
                    'hash': current_hash,
                    'last_checked': datetime.now().isoformat(),
                    'last_changed': datetime.now().isoformat()
                }
                self.email_sender.send_notification(url, changes_detected=True)
                return True
                
            else:
                # No changes
                logger.info(f"No changes for {url}")
                self.state[url]['last_checked'] = datetime.now().isoformat()
                return False
                
        except Exception as e:
            logger.error(f"Error monitoring {url}: {e}")
            self.email_sender.send_notification(url, error=str(e))
            return False
    
    def run_check(self):
        """Check all URLs"""
        logger.info("Starting monitoring check...")
        for url in self.config['urls']:
            self.check_url(url)
            time.sleep(5)  # Be polite between requests
        self.save_state()
        logger.info("Monitoring check completed")

def main():
    monitor = WebpageMonitor()
    monitor.run_check()

if __name__ == "__main__":
    main()