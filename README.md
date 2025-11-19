# 🎯 Domain Name Sniper

**Find valuable expiring domains automatically**

Domain Name Sniper is a comprehensive tool that monitors expiring domains, analyzes their value, checks for trademark conflicts, and alerts you to high-value opportunities. Built with Python, it features automated scanning, intelligent valuation algorithms, and a beautiful web dashboard.

![Score: 100 = Buy immediately | 70-99 = Strong opportunity | 50-69 = Maybe | <50 = Pass](https://img.shields.io/badge/Scoring-Smart%20Algorithm-blue)

## ✨ Features

- 🔍 **Automated Scanning** - Monitor expiring .com domains from multiple sources
- ⚖️ **Trademark Checking** - USPTO API integration to avoid conflicts
- 💰 **Smart Valuation** - Multi-factor algorithm estimates domain value
- 📊 **Traffic Analysis** - Historical traffic data via Wayback Machine
- 🎯 **Brandability Score** - Evaluates pronounceability and memorability
- 🔗 **Backlink Analysis** - Assesses domain authority
- 📧 **Alert System** - Email and SMS notifications for gems
- 🤖 **Auto-Registration** - Optional Namecheap API integration
- 🌐 **Web Dashboard** - Beautiful interface to browse opportunities
- 💾 **SQLite Database** - Track and manage found domains

## 🎪 Scoring System

Domains are scored 0-100 based on:

| Factor | Weight | Description |
|--------|--------|-------------|
| Length | 20% | Shorter domains are more valuable |
| Keywords | 25% | Premium keywords increase SEO value |
| Brandability | 20% | Easy to remember and pronounce |
| Traffic | 15% | Previous traffic from Wayback Machine |
| Backlinks | 10% | Number of inbound links |
| Extension | 10% | .com is most valuable |

### Score Categories

- **100 points** = "Buy immediately" 🔥
- **70-99** = "Strong opportunity" ⭐
- **50-69** = "Maybe" 💭
- **<50** = "Pass" ❌

## 📦 Installation

### Prerequisites

- Python 3.8+
- pip

### Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/domain_name_sniper.git
cd domain_name_sniper

# Install dependencies
pip install -r requirements.txt

# Copy environment configuration
cp .env.example .env

# Edit .env with your settings
nano .env
```

## 🚀 Quick Start

### 1. Scan for Domains

```bash
# Scan for expiring domains (uses sample data by default)
python main.py scan

# Scan with custom limit
python main.py scan --max 50
```

### 2. View Results

```bash
# Start web dashboard
python main.py web

# Visit http://localhost:5000 in your browser
```

### 3. List Domains (CLI)

```bash
# List all domains
python main.py list

# List high-value domains only
python main.py list --min-score 70

# Show statistics
python main.py stats
```

## 📊 Example Output

```
techflow.com expires in 3 days | No trademarks | Est. value: $5,000-$15,000 | Previous traffic: 10k/month | Score: 85/100 (Strong opportunity)
```

## 🔧 Configuration

### Email Alerts (Gmail Example)

```env
EMAIL_ENABLED=true
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
ALERT_EMAIL_TO=alerts@yourdomain.com
ALERT_SCORE_THRESHOLD=70
```

**Note:** For Gmail, use an [App Password](https://support.google.com/accounts/answer/185833) instead of your regular password.

### SMS Alerts (Twilio)

```env
SMS_ENABLED=true
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_FROM_NUMBER=+1234567890
TWILIO_TO_NUMBER=+1234567890
```

Sign up for [Twilio](https://www.twilio.com/) to get your credentials.

### Auto-Registration (Namecheap)

```env
AUTO_REGISTER_ENABLED=true
NAMECHEAP_API_USER=your_username
NAMECHEAP_API_KEY=your_api_key
NAMECHEAP_USERNAME=your_username
NAMECHEAP_CLIENT_IP=your_ip
AUTO_REGISTER_THRESHOLD=90
```

**⚠️ WARNING:** Auto-registration will actually purchase domains! Use with caution and test in sandbox mode first.

## 🎯 Usage Examples

### Daily Automated Scanning

Add to crontab:

```bash
# Run scan daily at 9 AM
0 9 * * * cd /path/to/domain_name_sniper && python main.py scan

# Send digest daily at 6 PM
0 18 * * * cd /path/to/domain_name_sniper && python main.py digest
```

### Using the Web Dashboard

```bash
python main.py web
```

Features:
- Browse all domains with filtering
- View detailed analysis for each domain
- See statistics dashboard
- Filter by score, status, etc.
- Responsive design for mobile

### API Usage

The web interface includes a simple API:

```bash
# Get all domains
curl http://localhost:5000/api/domains

# Get high-value domains
curl http://localhost:5000/api/domains?min_score=70

# Get statistics
curl http://localhost:5000/api/stats
```

## 🏗️ Architecture

```
domain_name_sniper/
├── src/
│   ├── scrapers/          # Domain scrapers
│   │   └── expiring_domains.py
│   ├── analyzers/         # Analysis engines
│   │   ├── trademark_checker.py
│   │   ├── domain_valuator.py
│   │   ├── traffic_analyzer.py
│   │   └── brandability.py
│   ├── database/          # SQLite database
│   │   └── db.py
│   ├── alerts/            # Notification system
│   │   └── notifier.py
│   ├── registrar/         # Domain registration
│   │   └── namecheap.py
│   └── web/               # Flask web app
│       ├── app.py
│       └── templates/
├── config.py              # Configuration
├── main.py               # CLI entry point
└── requirements.txt
```

## 🔍 Data Sources

- **Expiring Domains**: ExpiredDomains.net, PendingDelete.net (sample data included)
- **Trademarks**: USPTO TSDR API
- **Traffic**: Wayback Machine CDX API
- **Backlinks**: Placeholder (integrate Ahrefs/Moz/SEMrush API)

## ⚡ Advanced Features

### Custom Keyword Lists

Edit `config.py` to add your own premium keywords:

```python
PREMIUM_KEYWORDS = [
    'ai', 'tech', 'app', 'cloud', 'crypto',
    # Add your keywords here
]
```

### Adjust Scoring Weights

Customize the valuation algorithm in `config.py`:

```python
WEIGHTS = {
    'length': 0.20,
    'keywords': 0.25,
    'brandability': 0.20,
    'traffic': 0.15,
    'backlinks': 0.10,
    'extension': 0.10,
}
```

## 🐛 Troubleshooting

### No domains found

The default configuration uses sample domains for testing. To scrape real domains, you'll need to:

1. Implement proper scrapers for ExpiredDomains.net or similar sites
2. Handle rate limiting and CAPTCHA
3. Possibly use proxies for larger-scale scraping

### Email alerts not working

- For Gmail, make sure you're using an App Password
- Check your firewall allows SMTP connections
- Verify SMTP settings are correct

### Trademark checking seems inaccurate

The USPTO API is simplified in this implementation. For production use:
- Get an official USPTO API key
- Implement full TESS (Trademark Electronic Search System) integration
- Consider commercial trademark APIs

## 📝 Legal & Ethical Considerations

- **Trademarks**: Trademark checking is informational only, not legal advice
- **Scraping**: Respect robots.txt and rate limits
- **Registration**: Verify domain availability before auto-registering
- **Data**: Use APIs and scraping ethically and legally

## 🤝 Contributing

Contributions welcome! Areas for improvement:

- Additional domain scrapers
- Better backlink analysis integration
- Machine learning for valuation
- More comprehensive trademark checking
- Support for other TLDs (.io, .ai, .co, etc.)

## 📄 License

MIT License - see LICENSE file for details

## ⚠️ Disclaimer

This tool provides automated domain analysis and valuation estimates. Actual domain values may vary significantly based on market conditions, buyer interest, and other factors. Always conduct your own research before purchasing domains.

Trademark checking is for informational purposes only and does not constitute legal advice. Consult with a trademark attorney for legal matters.

Domain scraping should respect website terms of service and rate limits.

## 🙏 Acknowledgments

- ExpiredDomains.net for expired domain data
- USPTO for trademark data
- Wayback Machine for historical data
- Bootstrap for UI components

## 📧 Contact

For questions, issues, or suggestions, please open an issue on GitHub.

---

**Happy Domain Hunting! 🎯**
