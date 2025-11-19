# Quick Start Guide

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

## 2. Configure (Optional)

```bash
cp .env.example .env
# Edit .env if you want email/SMS alerts
```

## 3. Run Your First Scan

```bash
python main.py scan
```

This will:
- Find sample expiring domains
- Analyze each domain (length, keywords, brandability, traffic, trademarks)
- Calculate scores and value estimates
- Save results to SQLite database

## 4. View Results

### Option A: Web Dashboard (Recommended)

```bash
python main.py web
```

Then open http://localhost:5000 in your browser

### Option B: Command Line

```bash
# List all domains
python main.py list

# List only high-value domains (score ≥ 70)
python main.py list --min-score 70

# Show statistics
python main.py stats
```

## 5. Understanding the Output

When you scan, you'll see output like:

```
techflow.com expires in 3 days | No trademarks | Est. value: $5,000-$15,000 | Previous traffic: 10k/month | Score: 85/100 (Strong opportunity)
```

### Score Meanings:
- **100**: Buy immediately! 🔥
- **70-99**: Strong opportunity ⭐
- **50-69**: Maybe worth considering 💭
- **<50**: Pass ❌

## 6. Enable Alerts (Optional)

To get email alerts for high-value domains:

1. Edit `.env`:
```env
EMAIL_ENABLED=true
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
ALERT_EMAIL_TO=your-alerts@email.com
ALERT_SCORE_THRESHOLD=70
```

2. Run scan - you'll get emails for domains scoring ≥ 70

## 7. Schedule Daily Scans (Optional)

### Linux/Mac (crontab)

```bash
crontab -e
```

Add:
```
0 9 * * * cd /path/to/domain_name_sniper && python main.py scan
0 18 * * * cd /path/to/domain_name_sniper && python main.py digest
```

### Windows (Task Scheduler)

Create a scheduled task to run:
```
python C:\path\to\domain_name_sniper\main.py scan
```

## Commands Reference

```bash
# Scan for domains
python main.py scan                 # Default scan
python main.py scan --max 50        # Scan max 50 domains

# View results
python main.py list                 # List all
python main.py list --min-score 70  # List high-value only
python main.py stats                # Show statistics

# Alerts
python main.py digest               # Send daily digest email

# Web interface
python main.py web                  # Start dashboard
```

## What's Being Analyzed?

For each domain, the system checks:

1. **Length** (20% weight) - Shorter = better
2. **Keywords** (25% weight) - Contains valuable SEO terms?
3. **Brandability** (20% weight) - Easy to remember/pronounce?
4. **Traffic** (15% weight) - Historical traffic via Wayback Machine
5. **Backlinks** (10% weight) - SEO authority
6. **Extension** (10% weight) - .com is best
7. **Trademarks** - USPTO database check (penalty if conflict)

## Next Steps

1. Review high-value domains in the web dashboard
2. Research domains that interest you
3. Check actual availability on Namecheap/GoDaddy
4. Purchase valuable domains before they're gone!

## Need Help?

- Read the full [README.md](README.md)
- Check configuration in `config.py`
- Review example environment in `.env.example`

Happy domain hunting! 🎯
