"""Flask web application"""
from flask import Flask, render_template, request, jsonify
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import config
from src.database import Database, Domain


def create_app():
    """Create and configure Flask app"""
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.urandom(24)

    db = Database()

    @app.route('/')
    def index():
        """Home page - show top opportunities"""
        page = request.args.get('page', 1, type=int)
        per_page = 20
        offset = (page - 1) * per_page

        # Get filter parameters
        min_score = request.args.get('min_score', type=float)
        status = request.args.get('status', None)

        domains = db.get_domains(
            status=status,
            min_score=min_score,
            limit=per_page,
            offset=offset
        )

        stats = db.get_stats()

        return render_template('index.html',
                             domains=domains,
                             stats=stats,
                             page=page,
                             per_page=per_page)

    @app.route('/domain/<domain_name>')
    def domain_detail(domain_name):
        """Domain detail page"""
        domain = db.get_domain(domain_name)

        if not domain:
            return "Domain not found", 404

        return render_template('domain_detail.html', domain=domain)

    @app.route('/api/domains')
    def api_domains():
        """API endpoint for domains"""
        min_score = request.args.get('min_score', type=float)
        status = request.args.get('status', None)
        limit = request.args.get('limit', 100, type=int)

        domains = db.get_domains(
            status=status,
            min_score=min_score,
            limit=min(limit, 1000)  # Max 1000
        )

        return jsonify([d.to_dict() for d in domains])

    @app.route('/api/stats')
    def api_stats():
        """API endpoint for statistics"""
        stats = db.get_stats()
        return jsonify(stats)

    @app.route('/high-value')
    def high_value():
        """High-value domains page"""
        domains = db.get_high_value_domains()
        return render_template('high_value.html', domains=domains)

    @app.route('/about')
    def about():
        """About page"""
        return render_template('about.html')

    @app.template_filter('score_color')
    def score_color(score):
        """Get color class for score"""
        if score >= config.SCORE_BUY_IMMEDIATELY:
            return 'text-success fw-bold'
        elif score >= config.SCORE_STRONG_OPPORTUNITY:
            return 'text-primary'
        elif score >= config.SCORE_MAYBE:
            return 'text-warning'
        else:
            return 'text-secondary'

    @app.template_filter('category_badge')
    def category_badge(category):
        """Get bootstrap badge class for category"""
        badges = {
            'Buy immediately': 'badge bg-success',
            'Strong opportunity': 'badge bg-primary',
            'Maybe': 'badge bg-warning text-dark',
            'Pass': 'badge bg-secondary'
        }
        return badges.get(category, 'badge bg-secondary')

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(
        host=config.FLASK_HOST,
        port=config.FLASK_PORT,
        debug=config.FLASK_DEBUG
    )
