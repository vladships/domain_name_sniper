"""Database models and operations"""
import sqlite3
from datetime import datetime
from typing import List, Optional, Dict
import json
import config


class Domain:
    """Domain model"""

    def __init__(self, domain_name: str, expiry_date: str = None,
                 score: float = 0, length: int = 0, keywords: str = '',
                 has_trademark: bool = False, trademark_details: str = '',
                 previous_traffic: int = 0, backlinks: int = 0,
                 estimated_value_min: int = 0, estimated_value_max: int = 0,
                 brandability_score: float = 0, analysis_details: str = '',
                 status: str = 'new', registered: bool = False,
                 id: int = None, created_at: str = None, updated_at: str = None):
        self.id = id
        self.domain_name = domain_name
        self.expiry_date = expiry_date
        self.score = score
        self.length = length
        self.keywords = keywords
        self.has_trademark = has_trademark
        self.trademark_details = trademark_details
        self.previous_traffic = previous_traffic
        self.backlinks = backlinks
        self.estimated_value_min = estimated_value_min
        self.estimated_value_max = estimated_value_max
        self.brandability_score = brandability_score
        self.analysis_details = analysis_details
        self.status = status
        self.registered = registered
        self.created_at = created_at or datetime.now().isoformat()
        self.updated_at = updated_at or datetime.now().isoformat()

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'id': self.id,
            'domain_name': self.domain_name,
            'expiry_date': self.expiry_date,
            'score': self.score,
            'length': self.length,
            'keywords': self.keywords,
            'has_trademark': self.has_trademark,
            'trademark_details': self.trademark_details,
            'previous_traffic': self.previous_traffic,
            'backlinks': self.backlinks,
            'estimated_value_min': self.estimated_value_min,
            'estimated_value_max': self.estimated_value_max,
            'brandability_score': self.brandability_score,
            'analysis_details': self.analysis_details,
            'status': self.status,
            'registered': self.registered,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }

    def get_score_category(self) -> str:
        """Get score category based on thresholds"""
        if self.score >= config.SCORE_BUY_IMMEDIATELY:
            return "Buy immediately"
        elif self.score >= config.SCORE_STRONG_OPPORTUNITY:
            return "Strong opportunity"
        elif self.score >= config.SCORE_MAYBE:
            return "Maybe"
        else:
            return "Pass"


class Database:
    """Database operations"""

    def __init__(self, db_path: str = None):
        self.db_path = db_path or config.DATABASE_PATH
        self.init_db()

    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS domains (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                domain_name TEXT UNIQUE NOT NULL,
                expiry_date TEXT,
                score REAL DEFAULT 0,
                length INTEGER DEFAULT 0,
                keywords TEXT,
                has_trademark BOOLEAN DEFAULT 0,
                trademark_details TEXT,
                previous_traffic INTEGER DEFAULT 0,
                backlinks INTEGER DEFAULT 0,
                estimated_value_min INTEGER DEFAULT 0,
                estimated_value_max INTEGER DEFAULT 0,
                brandability_score REAL DEFAULT 0,
                analysis_details TEXT,
                status TEXT DEFAULT 'new',
                registered BOOLEAN DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                domain_id INTEGER,
                alert_type TEXT,
                sent_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (domain_id) REFERENCES domains (id)
            )
        ''')

        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_score ON domains(score DESC)
        ''')

        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_status ON domains(status)
        ''')

        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_expiry ON domains(expiry_date)
        ''')

        conn.commit()
        conn.close()

    def add_domain(self, domain: Domain) -> int:
        """Add a new domain"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute('''
                INSERT INTO domains (
                    domain_name, expiry_date, score, length, keywords,
                    has_trademark, trademark_details, previous_traffic,
                    backlinks, estimated_value_min, estimated_value_max,
                    brandability_score, analysis_details, status, registered
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                domain.domain_name, domain.expiry_date, domain.score,
                domain.length, domain.keywords, domain.has_trademark,
                domain.trademark_details, domain.previous_traffic,
                domain.backlinks, domain.estimated_value_min,
                domain.estimated_value_max, domain.brandability_score,
                domain.analysis_details, domain.status, domain.registered
            ))
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            # Domain already exists, update instead
            return self.update_domain(domain)
        finally:
            conn.close()

    def update_domain(self, domain: Domain) -> int:
        """Update existing domain"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE domains SET
                expiry_date = ?, score = ?, length = ?, keywords = ?,
                has_trademark = ?, trademark_details = ?, previous_traffic = ?,
                backlinks = ?, estimated_value_min = ?, estimated_value_max = ?,
                brandability_score = ?, analysis_details = ?, status = ?,
                registered = ?, updated_at = ?
            WHERE domain_name = ?
        ''', (
            domain.expiry_date, domain.score, domain.length, domain.keywords,
            domain.has_trademark, domain.trademark_details, domain.previous_traffic,
            domain.backlinks, domain.estimated_value_min, domain.estimated_value_max,
            domain.brandability_score, domain.analysis_details, domain.status,
            domain.registered, datetime.now().isoformat(), domain.domain_name
        ))

        conn.commit()
        domain_id = cursor.lastrowid
        conn.close()
        return domain_id

    def get_domain(self, domain_name: str) -> Optional[Domain]:
        """Get domain by name"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('SELECT * FROM domains WHERE domain_name = ?', (domain_name,))
        row = cursor.fetchone()
        conn.close()

        if row:
            return Domain(**dict(row))
        return None

    def get_domains(self, status: str = None, min_score: float = None,
                   limit: int = 100, offset: int = 0) -> List[Domain]:
        """Get domains with filters"""
        conn = self.get_connection()
        cursor = conn.cursor()

        query = 'SELECT * FROM domains WHERE 1=1'
        params = []

        if status:
            query += ' AND status = ?'
            params.append(status)

        if min_score is not None:
            query += ' AND score >= ?'
            params.append(min_score)

        query += ' ORDER BY score DESC, created_at DESC LIMIT ? OFFSET ?'
        params.extend([limit, offset])

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()

        return [Domain(**dict(row)) for row in rows]

    def get_high_value_domains(self, threshold: int = None) -> List[Domain]:
        """Get high-value domains above threshold"""
        threshold = threshold or config.ALERT_SCORE_THRESHOLD
        return self.get_domains(min_score=threshold)

    def get_stats(self) -> Dict:
        """Get database statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('SELECT COUNT(*) as total FROM domains')
        total = cursor.fetchone()['total']

        cursor.execute('SELECT COUNT(*) as count FROM domains WHERE score >= ?',
                      (config.SCORE_BUY_IMMEDIATELY,))
        buy_immediately = cursor.fetchone()['count']

        cursor.execute('SELECT COUNT(*) as count FROM domains WHERE score >= ? AND score < ?',
                      (config.SCORE_STRONG_OPPORTUNITY, config.SCORE_BUY_IMMEDIATELY))
        strong = cursor.fetchone()['count']

        cursor.execute('SELECT COUNT(*) as count FROM domains WHERE score >= ? AND score < ?',
                      (config.SCORE_MAYBE, config.SCORE_STRONG_OPPORTUNITY))
        maybe = cursor.fetchone()['count']

        cursor.execute('SELECT COUNT(*) as count FROM domains WHERE registered = 1')
        registered = cursor.fetchone()['count']

        cursor.execute('SELECT AVG(score) as avg_score FROM domains')
        avg_score = cursor.fetchone()['avg_score'] or 0

        conn.close()

        return {
            'total': total,
            'buy_immediately': buy_immediately,
            'strong_opportunity': strong,
            'maybe': maybe,
            'pass': total - buy_immediately - strong - maybe,
            'registered': registered,
            'avg_score': round(avg_score, 2)
        }

    def log_alert(self, domain_id: int, alert_type: str):
        """Log sent alert"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO alerts (domain_id, alert_type) VALUES (?, ?)
        ''', (domain_id, alert_type))

        conn.commit()
        conn.close()

    def has_alert_been_sent(self, domain_id: int, alert_type: str) -> bool:
        """Check if alert has been sent for domain"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT COUNT(*) as count FROM alerts
            WHERE domain_id = ? AND alert_type = ?
        ''', (domain_id, alert_type))

        count = cursor.fetchone()['count']
        conn.close()

        return count > 0
