import os
from dotenv import load_dotenv

load_dotenv()

# Monitoring Configuration
MONITOR_CONFIG = {
    'urls': [
        'http://www.sato-auto.com/UsedCarList.html',
        # Add more URLs here
    ],
    'check_interval_minutes': 1440,  # Check every day
    'user_agent': 'WebpageMonitorBot/1.0 (+https://github.com/lasthero/webpage-monitor)'
}

# Email Configuration (using environment variables)
EMAIL_CONFIG = {
    'smtp_server': os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
    'smtp_port': int(os.getenv('SMTP_PORT', 587)),
    'sender_email': os.getenv('SENDER_EMAIL'),
    'sender_password': os.getenv('SENDER_PASSWORD'),
    'receiver_emails': os.getenv('RECEIVER_EMAILS', '').split(','),
}

# File paths
STATE_FILE = 'monitor_state.json'