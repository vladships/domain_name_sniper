#!/usr/bin/env python3
"""
Domain Name Sniper - Main CLI
Find valuable expiring domains automatically
"""
import argparse
import sys
import logging
from datetime import datetime
import json

import config
from src.database import Database, Domain
from src.scrapers import ExpiringDomainsScraper
from src.scrapers.expiring_domains import BacklinkChecker
from src.analyzers import DomainValuator
from src.alerts import Notifier
from src.registrar import NamecheapAPI
from src.registrar.namecheap import AutoRegistrar
from src.web.app import create_app

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DomainSniper:
    """Main application class"""

    def __init__(self):
        self.db = Database()
        self.scraper = ExpiringDomainsScraper()
        self.valuator = DomainValuator()
        self.notifier = Notifier()
        self.auto_registrar = AutoRegistrar()

    def scan(self, max_domains: int = None):
        """
        Scan for expiring domains and evaluate them
        """
        max_domains = max_domains or config.MAX_DOMAINS_PER_RUN
        logger.info(f"Starting domain scan (max: {max_domains})")

        # Get expiring domains
        logger.info("Fetching expiring domains...")
        expiring_domains = self.scraper.get_expiring_domains(max_domains)
        logger.info(f"Found {len(expiring_domains)} domains to evaluate")

        if not expiring_domains:
            logger.warning("No domains found to evaluate")
            return

        # Evaluate each domain
        evaluated = 0
        high_value_count = 0

        for domain_data in expiring_domains:
            try:
                domain_name = domain_data['domain_name']
                expiry_date = domain_data.get('expiry_date')

                logger.info(f"Evaluating: {domain_name}")

                # Check if already in database
                existing = self.db.get_domain(domain_name)
                if existing:
                    logger.info(f"  Already analyzed, skipping: {domain_name}")
                    continue

                # Evaluate domain
                evaluation = self.valuator.evaluate(domain_name, expiry_date)

                # Create domain object
                domain = Domain(
                    domain_name=domain_name,
                    expiry_date=expiry_date,
                    score=evaluation['score'],
                    length=evaluation['analysis']['length']['length'],
                    keywords=', '.join(evaluation['analysis']['keywords']['keywords_found']),
                    has_trademark=evaluation['analysis']['trademark']['has_conflict'],
                    trademark_details=evaluation['analysis']['trademark']['details'],
                    previous_traffic=evaluation['analysis']['traffic'].get('estimated_monthly_traffic', 0),
                    backlinks=evaluation['analysis']['backlinks']['count'],
                    estimated_value_min=evaluation['estimated_value']['min'],
                    estimated_value_max=evaluation['estimated_value']['max'],
                    brandability_score=evaluation['analysis']['brandability']['score'],
                    analysis_details=json.dumps(evaluation['analysis'], indent=2),
                    status='new'
                )

                # Save to database
                domain_id = self.db.add_domain(domain)
                domain.id = domain_id
                evaluated += 1

                # Log result
                logger.info(f"  Score: {domain.score}/100 | {domain.get_score_category()}")
                logger.info(f"  Value: ${domain.estimated_value_min:,}-${domain.estimated_value_max:,}")

                # Send alert if high-value
                if domain.score >= config.ALERT_SCORE_THRESHOLD:
                    high_value_count += 1
                    logger.info(f"  🔥 High-value domain detected!")

                    # Check if alert already sent
                    if not self.db.has_alert_been_sent(domain_id, 'high_value'):
                        self.send_alert(domain)
                        self.db.log_alert(domain_id, 'high_value')

                    # Auto-register if enabled
                    if config.AUTO_REGISTER_ENABLED:
                        self.attempt_auto_register(domain)

            except Exception as e:
                logger.error(f"Error evaluating {domain_data.get('domain_name')}: {e}")
                continue

        # Summary
        logger.info("\n" + "="*60)
        logger.info("SCAN COMPLETE")
        logger.info(f"Evaluated: {evaluated} domains")
        logger.info(f"High-value: {high_value_count} domains")
        logger.info("="*60)

        # Get top domains
        top_domains = self.db.get_domains(min_score=config.SCORE_STRONG_OPPORTUNITY, limit=10)
        if top_domains:
            logger.info("\nTop 10 Opportunities:")
            for i, domain in enumerate(top_domains, 1):
                logger.info(f"{i}. {domain.domain_name} - Score: {domain.score}/100 - ${domain.estimated_value_min:,}-${domain.estimated_value_max:,}")

    def send_alert(self, domain: Domain):
        """Send alert for high-value domain"""
        logger.info(f"Sending alert for {domain.domain_name}")

        domain_data = {
            'domain_name': domain.domain_name,
            'score': domain.score,
            'category': domain.get_score_category(),
            'estimated_value': {
                'min': domain.estimated_value_min,
                'max': domain.estimated_value_max
            },
            'expiry_date': domain.expiry_date,
            'analysis': json.loads(domain.analysis_details) if domain.analysis_details else {}
        }

        result = self.notifier.send_domain_alert(domain_data)

        if result['email']['sent']:
            logger.info("  ✓ Email alert sent")
        if result['sms']['sent']:
            logger.info("  ✓ SMS alert sent")

    def attempt_auto_register(self, domain: Domain):
        """Attempt to auto-register domain"""
        domain_data = {
            'domain_name': domain.domain_name,
            'score': domain.score,
            'analysis': json.loads(domain.analysis_details) if domain.analysis_details else {}
        }

        result = self.auto_registrar.attempt_registration(domain_data)

        if result.get('registered'):
            logger.info(f"  ✅ Auto-registered: {domain.domain_name}")
            domain.registered = True
            domain.status = 'registered'
            self.db.update_domain(domain)
        else:
            logger.info(f"  Auto-register skipped: {result.get('reason')}")

    def send_digest(self):
        """Send daily digest of opportunities"""
        logger.info("Preparing daily digest...")

        # Get high-value domains from last 24 hours
        domains = self.db.get_high_value_domains()

        if not domains:
            logger.info("No high-value domains for digest")
            return

        domain_data_list = []
        for domain in domains:
            domain_data_list.append({
                'domain_name': domain.domain_name,
                'score': domain.score,
                'category': domain.get_score_category(),
                'estimated_value': {
                    'min': domain.estimated_value_min,
                    'max': domain.estimated_value_max
                },
                'expiry_date': domain.expiry_date
            })

        result = self.notifier.send_daily_digest(domain_data_list)

        if result['email']['sent']:
            logger.info(f"✓ Daily digest sent with {len(domains)} domains")

    def stats(self):
        """Show statistics"""
        stats = self.db.get_stats()

        print("\n" + "="*60)
        print("DOMAIN NAME SNIPER - STATISTICS")
        print("="*60)
        print(f"Total Domains:        {stats['total']}")
        print(f"Buy Immediately:      {stats['buy_immediately']} domains")
        print(f"Strong Opportunity:   {stats['strong_opportunity']} domains")
        print(f"Maybe:                {stats['maybe']} domains")
        print(f"Pass:                 {stats['pass']} domains")
        print(f"Registered:           {stats['registered']} domains")
        print(f"Average Score:        {stats['avg_score']}")
        print("="*60 + "\n")

    def list_domains(self, min_score: float = None, limit: int = 20):
        """List domains"""
        domains = self.db.get_domains(min_score=min_score, limit=limit)

        if not domains:
            print("No domains found")
            return

        print(f"\nFound {len(domains)} domains:\n")
        print(f"{'Domain':<30} {'Score':<8} {'Value Range':<25} {'Category':<20}")
        print("-" * 90)

        for domain in domains:
            value_range = f"${domain.estimated_value_min:,}-${domain.estimated_value_max:,}"
            print(f"{domain.domain_name:<30} {domain.score:<8.1f} {value_range:<25} {domain.get_score_category():<20}")

    def web(self):
        """Start web interface"""
        logger.info("Starting web interface...")
        app = create_app()
        app.run(
            host=config.FLASK_HOST,
            port=config.FLASK_PORT,
            debug=config.FLASK_DEBUG
        )


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='Domain Name Sniper - Find valuable expiring domains',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py scan                    # Scan for expiring domains
  python main.py scan --max 50           # Scan max 50 domains
  python main.py list                    # List all domains
  python main.py list --min-score 70     # List high-value domains
  python main.py stats                   # Show statistics
  python main.py digest                  # Send daily digest email
  python main.py web                     # Start web interface
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Command to run')

    # Scan command
    scan_parser = subparsers.add_parser('scan', help='Scan for expiring domains')
    scan_parser.add_argument('--max', type=int, help='Maximum domains to scan')

    # List command
    list_parser = subparsers.add_parser('list', help='List domains')
    list_parser.add_argument('--min-score', type=float, help='Minimum score filter')
    list_parser.add_argument('--limit', type=int, default=20, help='Maximum results')

    # Stats command
    subparsers.add_parser('stats', help='Show statistics')

    # Digest command
    subparsers.add_parser('digest', help='Send daily digest')

    # Web command
    subparsers.add_parser('web', help='Start web interface')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    # Initialize app
    sniper = DomainSniper()

    # Execute command
    try:
        if args.command == 'scan':
            sniper.scan(max_domains=args.max)
        elif args.command == 'list':
            sniper.list_domains(min_score=args.min_score, limit=args.limit)
        elif args.command == 'stats':
            sniper.stats()
        elif args.command == 'digest':
            sniper.send_digest()
        elif args.command == 'web':
            sniper.web()
    except KeyboardInterrupt:
        logger.info("\nInterrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
