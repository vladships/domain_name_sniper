"""Configuration settings for Domain Name Sniper"""
import os
from dotenv import load_dotenv

load_dotenv()

# Database
DATABASE_PATH = os.getenv('DATABASE_PATH', 'domains.db')

# Scraping
MAX_DOMAINS_PER_RUN = int(os.getenv('MAX_DOMAINS_PER_RUN', '100'))
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'

# Scoring thresholds
SCORE_BUY_IMMEDIATELY = 100
SCORE_STRONG_OPPORTUNITY = 70
SCORE_MAYBE = 50
SCORE_PASS = 0

# Domain valuation weights
WEIGHTS = {
    'length': 0.20,  # Shorter is better
    'keywords': 0.25,  # SEO value
    'brandability': 0.20,  # Easy to remember/pronounce
    'traffic': 0.15,  # Previous traffic
    'backlinks': 0.10,  # Number of backlinks
    'extension': 0.10,  # .com is best
}

# Premium keywords (high SEO value)
PREMIUM_KEYWORDS = [
    'ai', 'tech', 'app', 'cloud', 'data', 'crypto', 'nft', 'web3',
    'digital', 'online', 'smart', 'pro', 'expert', 'solution',
    'software', 'dev', 'code', 'hub', 'labs', 'studio', 'agency',
    'shop', 'store', 'market', 'buy', 'sell', 'pay', 'finance',
    'health', 'fit', 'food', 'travel', 'book', 'learn', 'edu'
]

# Alert settings
ALERT_SCORE_THRESHOLD = int(os.getenv('ALERT_SCORE_THRESHOLD', '70'))
EMAIL_ENABLED = os.getenv('EMAIL_ENABLED', 'false').lower() == 'true'
SMS_ENABLED = os.getenv('SMS_ENABLED', 'false').lower() == 'true'

# Email settings
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
SMTP_USERNAME = os.getenv('SMTP_USERNAME', '')
SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
ALERT_EMAIL_TO = os.getenv('ALERT_EMAIL_TO', '')

# Twilio settings (for SMS)
TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', '')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', '')
TWILIO_FROM_NUMBER = os.getenv('TWILIO_FROM_NUMBER', '')
TWILIO_TO_NUMBER = os.getenv('TWILIO_TO_NUMBER', '')

# USPTO API
USPTO_API_KEY = os.getenv('USPTO_API_KEY', '')  # Optional, public API available

# Namecheap API
NAMECHEAP_API_USER = os.getenv('NAMECHEAP_API_USER', '')
NAMECHEAP_API_KEY = os.getenv('NAMECHEAP_API_KEY', '')
NAMECHEAP_USERNAME = os.getenv('NAMECHEAP_USERNAME', '')
NAMECHEAP_CLIENT_IP = os.getenv('NAMECHEAP_CLIENT_IP', '')
AUTO_REGISTER_ENABLED = os.getenv('AUTO_REGISTER_ENABLED', 'false').lower() == 'true'
AUTO_REGISTER_THRESHOLD = int(os.getenv('AUTO_REGISTER_THRESHOLD', '90'))

# Web interface
FLASK_PORT = int(os.getenv('FLASK_PORT', '5000'))
FLASK_HOST = os.getenv('FLASK_HOST', '0.0.0.0')
FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'false').lower() == 'true'
