"""Alert notification system"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging
from typing import List, Dict
import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Notifier:
    """Send alerts via email and SMS"""

    def __init__(self):
        self.email_enabled = config.EMAIL_ENABLED
        self.sms_enabled = config.SMS_ENABLED

    def send_domain_alert(self, domain_data: Dict) -> Dict:
        """
        Send alert for high-value domain
        Returns dict with status of each notification method
        """
        results = {
            'email': {'sent': False, 'error': None},
            'sms': {'sent': False, 'error': None}
        }

        # Send email alert
        if self.email_enabled and config.ALERT_EMAIL_TO:
            try:
                self._send_email_alert(domain_data)
                results['email']['sent'] = True
                logger.info(f"Email alert sent for {domain_data['domain_name']}")
            except Exception as e:
                results['email']['error'] = str(e)
                logger.error(f"Email alert failed: {e}")

        # Send SMS alert
        if self.sms_enabled and config.TWILIO_TO_NUMBER:
            try:
                self._send_sms_alert(domain_data)
                results['sms']['sent'] = True
                logger.info(f"SMS alert sent for {domain_data['domain_name']}")
            except Exception as e:
                results['sms']['error'] = str(e)
                logger.error(f"SMS alert failed: {e}")

        return results

    def send_daily_digest(self, domains: List[Dict]) -> Dict:
        """Send daily digest of opportunities"""
        if not domains:
            logger.info("No domains for daily digest")
            return {'sent': False}

        results = {'email': {'sent': False, 'error': None}}

        if self.email_enabled and config.ALERT_EMAIL_TO:
            try:
                self._send_digest_email(domains)
                results['email']['sent'] = True
                logger.info(f"Daily digest sent with {len(domains)} domains")
            except Exception as e:
                results['email']['error'] = str(e)
                logger.error(f"Digest email failed: {e}")

        return results

    def _send_email_alert(self, domain_data: Dict):
        """Send email alert for single domain"""
        subject = f"🚨 High-Value Domain Alert: {domain_data['domain_name']}"

        body = self._format_email_body(domain_data)

        self._send_email(subject, body)

    def _send_digest_email(self, domains: List[Dict]):
        """Send daily digest email"""
        subject = f"📊 Daily Domain Opportunities - {len(domains)} Found"

        body = "Daily Domain Opportunities Report\n"
        body += "=" * 50 + "\n\n"

        # Sort by score
        sorted_domains = sorted(domains, key=lambda d: d.get('score', 0), reverse=True)

        for i, domain in enumerate(sorted_domains[:20], 1):  # Top 20
            body += f"{i}. {domain['domain_name']}\n"
            body += f"   Score: {domain.get('score', 0)}/100\n"
            body += f"   Category: {domain.get('category', 'Unknown')}\n"
            value = domain.get('estimated_value', {})
            body += f"   Value: ${value.get('min', 0):,}-${value.get('max', 0):,}\n"
            body += f"   Expiry: {domain.get('expiry_date', 'Unknown')}\n"
            body += "\n"

        self._send_email(subject, body)

    def _format_email_body(self, domain_data: Dict) -> str:
        """Format email body for domain alert"""
        body = f"High-Value Domain Opportunity Found!\n\n"
        body += "=" * 50 + "\n\n"

        body += f"Domain: {domain_data['domain_name']}\n"
        body += f"Score: {domain_data.get('score', 0)}/100\n"
        body += f"Category: {domain_data.get('category', 'Unknown')}\n\n"

        # Value estimate
        value = domain_data.get('estimated_value', {})
        body += f"Estimated Value: ${value.get('min', 0):,} - ${value.get('max', 0):,}\n\n"

        # Expiry
        if domain_data.get('expiry_date'):
            body += f"Expires: {domain_data['expiry_date']}\n\n"

        # Analysis details
        analysis = domain_data.get('analysis', {})

        body += "Analysis:\n"
        body += "-" * 30 + "\n"

        # Length
        length_data = analysis.get('length', {})
        body += f"Length: {length_data.get('length', 0)} chars ({length_data.get('rating', 'N/A')})\n"

        # Keywords
        keywords_data = analysis.get('keywords', {})
        if keywords_data.get('keywords_found'):
            body += f"Keywords: {', '.join(keywords_data['keywords_found'])}\n"

        # Brandability
        brand_data = analysis.get('brandability', {})
        body += f"Brandability: {brand_data.get('score', 0)}/100\n"

        # Traffic
        traffic_data = analysis.get('traffic', {})
        if traffic_data.get('estimated_monthly_traffic', 0) > 0:
            body += f"Previous Traffic: {traffic_data['estimated_monthly_traffic']:,}/month\n"

        # Trademark
        trademark_data = analysis.get('trademark', {})
        if trademark_data.get('has_conflict'):
            body += f"⚠️ TRADEMARK WARNING: {trademark_data.get('details', '')}\n"
        else:
            body += "✓ No trademark conflicts\n"

        body += "\n" + "=" * 50 + "\n"
        body += "Act fast to secure this opportunity!\n"

        return body

    def _send_email(self, subject: str, body: str):
        """Send email via SMTP"""
        if not config.SMTP_USERNAME or not config.SMTP_PASSWORD:
            logger.warning("SMTP credentials not configured")
            return

        msg = MIMEMultipart()
        msg['From'] = config.SMTP_USERNAME
        msg['To'] = config.ALERT_EMAIL_TO
        msg['Subject'] = subject

        msg.attach(MIMEText(body, 'plain'))

        # Connect to SMTP server
        with smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT) as server:
            server.starttls()
            server.login(config.SMTP_USERNAME, config.SMTP_PASSWORD)
            server.send_message(msg)

    def _send_sms_alert(self, domain_data: Dict):
        """Send SMS alert via Twilio"""
        try:
            from twilio.rest import Client
        except ImportError:
            logger.error("Twilio library not available")
            return

        if not config.TWILIO_ACCOUNT_SID or not config.TWILIO_AUTH_TOKEN:
            logger.warning("Twilio credentials not configured")
            return

        client = Client(config.TWILIO_ACCOUNT_SID, config.TWILIO_AUTH_TOKEN)

        # Format SMS message (max 160 chars for single message)
        value = domain_data.get('estimated_value', {})
        message = (
            f"🚨 Domain Alert: {domain_data['domain_name']} | "
            f"Score: {domain_data.get('score', 0)}/100 | "
            f"Value: ${value.get('min', 0):,}-${value.get('max', 0):,}"
        )

        client.messages.create(
            body=message,
            from_=config.TWILIO_FROM_NUMBER,
            to=config.TWILIO_TO_NUMBER
        )


class SlackNotifier:
    """
    Optional: Send alerts to Slack
    """

    def __init__(self, webhook_url: str = None):
        self.webhook_url = webhook_url

    def send_alert(self, domain_data: Dict):
        """Send Slack notification"""
        if not self.webhook_url:
            return

        import requests

        # Format Slack message
        message = {
            "text": f"🚨 High-Value Domain: {domain_data['domain_name']}",
            "attachments": [{
                "color": "good",
                "fields": [
                    {"title": "Score", "value": f"{domain_data.get('score', 0)}/100", "short": True},
                    {"title": "Category", "value": domain_data.get('category', 'Unknown'), "short": True},
                    {"title": "Estimated Value", "value": f"${domain_data.get('estimated_value', {}).get('min', 0):,}-${domain_data.get('estimated_value', {}).get('max', 0):,}", "short": False}
                ]
            }]
        }

        requests.post(self.webhook_url, json=message)
