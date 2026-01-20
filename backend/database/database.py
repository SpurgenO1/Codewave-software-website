"""
Database module for CodeWave Technologies
Handles all database operations with SQLite
"""

import sqlite3
import json
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any, Tuple
import logging
from contextlib import contextmanager

logger = logging.getLogger(__name__)

class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.connection = None
        self.connect()
    
    def connect(self):
        """Establish database connection"""
        try:
            self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
            self.connection.row_factory = sqlite3.Row
            self.connection.execute("PRAGMA foreign_keys = ON")
            self.connection.execute("PRAGMA journal_mode = WAL")
            logger.info(f"Connected to database: {self.db_path}")
        except sqlite3.Error as e:
            logger.error(f"Error connecting to database: {e}")
            raise
    
    @contextmanager
    def get_cursor(self):
        """Context manager for database cursor"""
        cursor = self.connection.cursor()
        try:
            yield cursor
            self.connection.commit()
        except Exception as e:
            self.connection.rollback()
            raise e
        finally:
            cursor.close()
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")
    
    def create_tables(self):
        """Create necessary tables if they don't exist"""
        try:
            with self.get_cursor() as cursor:
                # Enquiries table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS enquiries (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        email TEXT NOT NULL,
                        phone TEXT,
                        company TEXT,
                        service TEXT,
                        budget TEXT,
                        message TEXT NOT NULL,
                        newsletter BOOLEAN DEFAULT 0,
                        status TEXT DEFAULT 'new',
                        ip_address TEXT,
                        user_agent TEXT,
                        source TEXT DEFAULT 'website_contact_form',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        CONSTRAINT valid_status CHECK (status IN ('new', 'contacted', 'in_progress', 'completed', 'archived'))
                    )
                ''')
                
                # Create index for faster queries
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_enquiries_email ON enquiries(email)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_enquiries_status ON enquiries(status)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_enquiries_created_at ON enquiries(created_at)')
                
                # Subscribers table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS subscribers (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        email TEXT UNIQUE NOT NULL,
                        subscribed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        unsubscribed_at TIMESTAMP,
                        active BOOLEAN DEFAULT 1,
                        source TEXT DEFAULT 'website',
                        confirmation_token TEXT,
                        confirmed BOOLEAN DEFAULT 1
                    )
                ''')
                
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_subscribers_email ON subscribers(email)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_subscribers_active ON subscribers(active)')
                
                # Projects table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS projects (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        description TEXT,
                        short_description TEXT,
                        category TEXT,
                        technologies TEXT,
                        client TEXT,
                        duration TEXT,
                        results TEXT,
                        featured_image TEXT,
                        gallery TEXT,
                        featured BOOLEAN DEFAULT 0,
                        sort_order INTEGER DEFAULT 0,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_projects_category ON projects(category)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_projects_featured ON projects(featured)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_projects_sort_order ON projects(sort_order)')
                
                # Analytics table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS analytics (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        session_id TEXT,
                        user_id TEXT,
                        page_url TEXT NOT NULL,
                        referrer TEXT,
                        user_agent TEXT,
                        ip_address TEXT,
                        event_type TEXT DEFAULT 'page_view',
                        event_data TEXT,
                        metadata TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_analytics_session ON analytics(session_id)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_analytics_created_at ON analytics(created_at)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_analytics_event_type ON analytics(event_type)')
                
                # Users table (for admin panel)
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE NOT NULL,
                        email TEXT UNIQUE NOT NULL,
                        password_hash TEXT NOT NULL,
                        role TEXT DEFAULT 'admin',
                        last_login TIMESTAMP,
                        is_active BOOLEAN DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Settings table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS settings (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        key TEXT UNIQUE NOT NULL,
                        value TEXT,
                        description TEXT,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Insert default settings
                default_settings = [
                    ('site_name', 'CodeWave Technologies', 'Website name'),
                    ('site_email', 'hello@codewave.tech', 'Default contact email'),
                    ('site_phone', '+1 (555) 123-4567', 'Contact phone number'),
                    ('site_address', '123 Innovation Drive, Tech Valley, CA 94000', 'Business address'),
                    ('contact_form_enabled', '1', 'Enable contact form'),
                    ('newsletter_enabled', '1', 'Enable newsletter subscription'),
                    ('maintenance_mode', '0', 'Maintenance mode flag'),
                    ('recaptcha_enabled', '0', 'Enable reCAPTCHA'),
                    ('smtp_enabled', '0', 'Enable email notifications')
                ]
                
                for key, value, description in default_settings:
                    cursor.execute('''
                        INSERT OR IGNORE INTO settings (key, value, description)
                        VALUES (?, ?, ?)
                    ''', (key, value, description))
                
                # Insert default admin user if not exists
                cursor.execute("SELECT COUNT(*) as count FROM users WHERE username = 'admin'")
                if cursor.fetchone()['count'] == 0:
                    # Default password: admin123 (change in production!)
                    import hashlib
                    password_hash = hashlib.sha256('admin123'.encode()).hexdigest()
                    
                    cursor.execute('''
                        INSERT INTO users (username, email, password_hash, role)
                        VALUES (?, ?, ?, ?)
                    ''', ('admin', 'admin@codewave.tech', password_hash, 'superadmin'))
                
                # Insert sample projects if table is empty
                cursor.execute("SELECT COUNT(*) as count FROM projects")
                if cursor.fetchone()['count'] == 0:
                    self._insert_sample_projects(cursor)
                
                logger.info("Database tables created successfully")
                
        except sqlite3.Error as e:
            logger.error(f"Error creating tables: {e}")
            raise
    
    def _insert_sample_projects(self, cursor):
        """Insert sample project data"""
        sample_projects = [
            {
                'title': 'FinTech Analytics Platform',
                'description': 'A comprehensive financial analytics platform processing real-time market data for investment firms with advanced visualization and predictive analytics.',
                'short_description': 'Real-time financial analytics platform for investment firms',
                'category': 'web,cloud,analytics',
                'technologies': 'React,Node.js,AWS,Redshift,Docker,Kubernetes,Python',
                'client': 'Global Financial Group',
                'duration': '6 months',
                'results': '{"roi": "200%", "uptime": "99.99%", "analysis_speed": "75% faster", "data_processed": "10TB daily", "clients": "50+ financial institutions"}',
                'featured': 1,
                'sort_order': 1
            },
            {
                'title': 'Wellness Tracker Mobile App',
                'description': 'A comprehensive mobile application for tracking fitness, nutrition, and mental wellness with AI-powered personalized recommendations and social features.',
                'short_description': 'AI-powered wellness tracking application',
                'category': 'mobile,health,ai',
                'technologies': 'React Native,Firebase,HealthKit,Google Fit,Python,TensorFlow',
                'client': 'HealthInnovate Inc.',
                'duration': '4 months',
                'results': '{"downloads": "500K+", "rating": "4.8", "user_retention": "85%", "active_users": "100K+", "revenue": "$2M+ annual"}',
                'featured': 1,
                'sort_order': 2
            },
            {
                'title': 'Luxury Fashion E-commerce Platform',
                'description': 'A premium e-commerce platform for luxury fashion brands featuring AR try-on, virtual fitting rooms, personalized recommendations, and seamless checkout experience.',
                'short_description': 'Premium e-commerce with AR try-on features',
                'category': 'web,ecommerce,design',
                'technologies': 'Vue.js,Laravel,MySQL,Three.js,Redis,Stripe',
                'client': 'StyleLux Fashion Group',
                'duration': '5 months',
                'results': '{"conversion_rate": "35%", "load_time": "2s", "mobile_traffic": "65%", "revenue_growth": "150%", "cart_abandonment": "-40%"}',
                'featured': 1,
                'sort_order': 3
            },
            {
                'title': 'Predictive Maintenance System',
                'description': 'AI-powered predictive maintenance system for manufacturing equipment using IoT sensors and machine learning to reduce downtime and optimize maintenance schedules.',
                'short_description': 'AI-driven equipment maintenance prediction',
                'category': 'iot,ai,cloud,analytics',
                'technologies': 'Python,TensorFlow,AWS IoT,React,PostgreSQL,Docker',
                'client': 'ManufactureCorp Global',
                'duration': '8 months',
                'results': '{"downtime_reduction": "60%", "maintenance_cost": "-45%", "equipment_lifetime": "+30%", "roi": "300%", "prediction_accuracy": "92%"}',
                'featured': 0,
                'sort_order': 4
            },
            {
                'title': 'Educational Learning Management System',
                'description': 'A comprehensive learning management system with interactive courses, live classes, progress tracking, and certification for educational institutions and corporate training.',
                'short_description': 'Interactive learning management platform',
                'category': 'web,education,cloud',
                'technologies': 'React,Node.js,MongoDB,Socket.io,FFmpeg,Stripe',
                'client': 'EduTech Solutions',
                'duration': '7 months',
                'results': '{"students": "100K+", "courses": "500+", "completion_rate": "75%", "instructor_satisfaction": "95%", "revenue": "$5M+ annual"}',
                'featured': 0,
                'sort_order': 5
            }
        ]
        
        for project in sample_projects:
            cursor.execute('''
                INSERT INTO projects (title, description, short_description, category, technologies, client, duration, results, featured, sort_order)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                project['title'],
                project['description'],
                project['short_description'],
                project['category'],
                project['technologies'],
                project['client'],
                project['duration'],
                project['results'],
                project['featured'],
                project['sort_order']
            ))
        
        logger.info(f"Inserted {len(sample_projects)} sample projects")
    
    # Enquiry Operations
    def save_enquiry(self, enquiry_data: Dict[str, Any]) -> int:
        """Save a new enquiry to the database"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute('''
                    INSERT INTO enquiries (
                        name, email, phone, company, service, budget, message, 
                        newsletter, ip_address, user_agent
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    enquiry_data['name'],
                    enquiry_data['email'],
                    enquiry_data.get('phone', ''),
                    enquiry_data.get('company', ''),
                    enquiry_data.get('service', ''),
                    enquiry_data.get('budget', ''),
                    enquiry_data['message'],
                    1 if enquiry_data.get('newsletter', False) else 0,
                    enquiry_data.get('ip_address', ''),
                    enquiry_data.get('user_agent', '')
                ))
                
                enquiry_id = cursor.lastrowid
                logger.info(f"Enquiry saved with ID: {enquiry_id}")
                return enquiry_id
                
        except sqlite3.Error as e:
            logger.error(f"Error saving enquiry: {e}")
            raise
    
    def get_enquiries(self, limit: int = 50, offset: int = 0, status: str = None) -> List[Dict]:
        """Get all enquiries with pagination"""
        try:
            with self.get_cursor() as cursor:
                query = '''
                    SELECT * FROM enquiries 
                '''
                params = []
                
                if status:
                    query += ' WHERE status = ?'
                    params.append(status)
                
                query += ' ORDER BY created_at DESC LIMIT ? OFFSET ?'
                params.extend([limit, offset])
                
                cursor.execute(query, params)
                return [dict(row) for row in cursor.fetchall()]
                
        except sqlite3.Error as e:
            logger.error(f"Error fetching enquiries: {e}")
            return []
    
    def get_enquiry_by_id(self, enquiry_id: int) -> Optional[Dict]:
        """Get single enquiry by ID"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute('SELECT * FROM enquiries WHERE id = ?', (enquiry_id,))
                row = cursor.fetchone()
                return dict(row) if row else None
                
        except sqlite3.Error as e:
            logger.error(f"Error fetching enquiry {enquiry_id}: {e}")
            return None
    
    def update_enquiry_status(self, enquiry_id: int, status: str) -> bool:
        """Update enquiry status"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute('''
                    UPDATE enquiries 
                    SET status = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (status, enquiry_id))
                
                return cursor.rowcount > 0
                
        except sqlite3.Error as e:
            logger.error(f"Error updating enquiry status: {e}")
            return False
    
    def get_enquiry_count(self, status: str = None) -> int:
        """Get total number of enquiries"""
        try:
            with self.get_cursor() as cursor:
                if status:
                    cursor.execute('SELECT COUNT(*) as count FROM enquiries WHERE status = ?', (status,))
                else:
                    cursor.execute('SELECT COUNT(*) as count FROM enquiries')
                
                return cursor.fetchone()['count']
                
        except sqlite3.Error as e:
            logger.error(f"Error counting enquiries: {e}")
            return 0
    
    # Subscriber Operations
    def save_subscriber(self, email: str, source: str = 'website') -> int:
        """Save a new newsletter subscriber"""
        try:
            with self.get_cursor() as cursor:
                # Check if email already exists
                cursor.execute("SELECT id FROM subscribers WHERE email = ?", (email,))
                existing = cursor.fetchone()
                
                if existing:
                    # Update existing subscriber to active
                    cursor.execute('''
                        UPDATE subscribers 
                        SET active = 1, unsubscribed_at = NULL, source = ?
                        WHERE email = ?
                    ''', (source, email))
                    subscriber_id = existing['id']
                else:
                    # Insert new subscriber
                    cursor.execute('''
                        INSERT INTO subscribers (email, active, source)
                        VALUES (?, 1, ?)
                    ''', (email, source))
                    subscriber_id = cursor.lastrowid
                
                logger.info(f"Subscriber saved/updated with ID: {subscriber_id}")
                return subscriber_id
                
        except sqlite3.Error as e:
            logger.error(f"Error saving subscriber: {e}")
            raise
    
    def check_subscriber(self, email: str) -> bool:
        """Check if email is already subscribed"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute('''
                    SELECT id FROM subscribers 
                    WHERE email = ? AND active = 1
                ''', (email,))
                return cursor.fetchone() is not None
                
        except sqlite3.Error as e:
            logger.error(f"Error checking subscriber: {e}")
            return False
    
    def unsubscribe(self, email: str) -> bool:
        """Unsubscribe email from newsletter"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute('''
                    UPDATE subscribers 
                    SET active = 0, unsubscribed_at = CURRENT_TIMESTAMP
                    WHERE email = ?
                ''', (email,))
                
                return cursor.rowcount > 0
                
        except sqlite3.Error as e:
            logger.error(f"Error unsubscribing {email}: {e}")
            return False
    
    def get_subscribers(self, active_only: bool = True, limit: int = 100, offset: int = 0) -> List[Dict]:
        """Get all subscribers"""
        try:
            with self.get_cursor() as cursor:
                if active_only:
                    cursor.execute('''
                        SELECT * FROM subscribers 
                        WHERE active = 1 
                        ORDER BY subscribed_at DESC 
                        LIMIT ? OFFSET ?
                    ''', (limit, offset))
                else:
                    cursor.execute('''
                        SELECT * FROM subscribers 
                        ORDER BY subscribed_at DESC 
                        LIMIT ? OFFSET ?
                    ''', (limit, offset))
                
                return [dict(row) for row in cursor.fetchall()]
                
        except sqlite3.Error as e:
            logger.error(f"Error fetching subscribers: {e}")
            return []
    
    # Project Operations
    def get_projects(self, featured_only: bool = False, category: str = None, 
                    limit: int = 100, offset: int = 0) -> List[Dict]:
        """Get portfolio projects"""
        try:
            with self.get_cursor() as cursor:
                query = 'SELECT * FROM projects'
                params = []
                
                conditions = []
                if featured_only:
                    conditions.append('featured = 1')
                if category:
                    conditions.append('category LIKE ?')
                    params.append(f'%{category}%')
                
                if conditions:
                    query += ' WHERE ' + ' AND '.join(conditions)
                
                query += ' ORDER BY sort_order ASC, created_at DESC LIMIT ? OFFSET ?'
                params.extend([limit, offset])
                
                cursor.execute(query, params)
                
                projects = []
                for row in cursor.fetchall():
                    project = dict(row)
                    # Parse JSON results
                    if project.get('results'):
                        try:
                            project['results'] = json.loads(project['results'])
                        except:
                            project['results'] = {}
                    projects.append(project)
                
                return projects
                
        except sqlite3.Error as e:
            logger.error(f"Error fetching projects: {e}")
            return []
    
    def get_project_by_id(self, project_id: int) -> Optional[Dict]:
        """Get single project by ID"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute('SELECT * FROM projects WHERE id = ?', (project_id,))
                row = cursor.fetchone()
                
                if row:
                    project = dict(row)
                    if project.get('results'):
                        try:
                            project['results'] = json.loads(project['results'])
                        except:
                            project['results'] = {}
                    return project
                return None
                
        except sqlite3.Error as e:
            logger.error(f"Error fetching project {project_id}: {e}")
            return None
    
    def get_project_count(self) -> int:
        """Get total number of projects"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute('SELECT COUNT(*) as count FROM projects')
                return cursor.fetchone()['count']
                
        except sqlite3.Error as e:
            logger.error(f"Error counting projects: {e}")
            return 0
    
    # Analytics Operations
    def save_analytics(self, analytics_data: Dict[str, Any]) -> int:
        """Save analytics data"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute('''
                    INSERT INTO analytics (
                        session_id, user_id, page_url, referrer, user_agent, 
                        ip_address, event_type, event_data, metadata
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    analytics_data.get('session_id', ''),
                    analytics_data.get('user_id', ''),
                    analytics_data.get('page_url', ''),
                    analytics_data.get('referrer', ''),
                    analytics_data.get('user_agent', ''),
                    analytics_data.get('ip_address', ''),
                    analytics_data.get('event_type', 'page_view'),
                    analytics_data.get('event_data', ''),
                    analytics_data.get('metadata', '')
                ))
                
                analytics_id = cursor.lastrowid
                return analytics_id
                
        except sqlite3.Error as e:
            logger.error(f"Error saving analytics: {e}")
            raise
    
    def get_analytics(self, start_date: datetime = None, end_date: datetime = None, 
                     event_type: str = None, limit: int = 1000) -> List[Dict]:
        """Get analytics data"""
        try:
            with self.get_cursor() as cursor:
                query = 'SELECT * FROM analytics'
                params = []
                
                conditions = []
                if start_date:
                    conditions.append('created_at >= ?')
                    params.append(start_date.isoformat())
                if end_date:
                    conditions.append('created_at <= ?')
                    params.append(end_date.isoformat())
                if event_type:
                    conditions.append('event_type = ?')
                    params.append(event_type)
                
                if conditions:
                    query += ' WHERE ' + ' AND '.join(conditions)
                
                query += ' ORDER BY created_at DESC LIMIT ?'
                params.append(limit)
                
                cursor.execute(query, params)
                return [dict(row) for row in cursor.fetchall()]
                
        except sqlite3.Error as e:
            logger.error(f"Error fetching analytics: {e}")
            return []
    
    # Statistics Operations
    def get_stats(self, start_date: datetime = None) -> Dict[str, Any]:
        """Get website statistics"""
        try:
            with self.get_cursor() as cursor:
                stats = {}
                
                # Total enquiries
                if start_date:
                    cursor.execute('''
                        SELECT COUNT(*) as count FROM enquiries 
                        WHERE created_at >= ?
                    ''', (start_date.isoformat(),))
                else:
                    cursor.execute('SELECT COUNT(*) as count FROM enquiries')
                stats['total_enquiries'] = cursor.fetchone()['count']
                
                # New enquiries (last 7 days)
                week_ago = datetime.now() - timedelta(days=7)
                cursor.execute('''
                    SELECT COUNT(*) as count FROM enquiries 
                    WHERE created_at >= ?
                ''', (week_ago.isoformat(),))
                stats['recent_enquiries'] = cursor.fetchone()['count']
                
                # Enquiries by status
                cursor.execute('''
                    SELECT status, COUNT(*) as count 
                    FROM enquiries 
                    GROUP BY status
                ''')
                stats['enquiries_by_status'] = dict(cursor.fetchall())
                
                # Total subscribers
                cursor.execute('SELECT COUNT(*) as count FROM subscribers WHERE active = 1')
                stats['total_subscribers'] = cursor.fetchone()['count']
                
                # New subscribers (last 30 days)
                month_ago = datetime.now() - timedelta(days=30)
                cursor.execute('''
                    SELECT COUNT(*) as count FROM subscribers 
                    WHERE active = 1 AND subscribed_at >= ?
                ''', (month_ago.isoformat(),))
                stats['recent_subscribers'] = cursor.fetchone()['count']
                
                # Total page views
                if start_date:
                    cursor.execute('''
                        SELECT COUNT(*) as count FROM analytics 
                        WHERE event_type = 'page_view' AND created_at >= ?
                    ''', (start_date.isoformat(),))
                else:
                    cursor.execute("SELECT COUNT(*) as count FROM analytics WHERE event_type = 'page_view'")
                stats['total_page_views'] = cursor.fetchone()['count']
                
                # Popular pages
                cursor.execute('''
                    SELECT page_url, COUNT(*) as views 
                    FROM analytics 
                    WHERE event_type = 'page_view' 
                    GROUP BY page_url 
                    ORDER BY views DESC 
                    LIMIT 10
                ''')
                stats['popular_pages'] = [dict(row) for row in cursor.fetchall()]
                
                # Projects count
                cursor.execute('SELECT COUNT(*) as count FROM projects')
                stats['total_projects'] = cursor.fetchone()['count']
                
                # Featured projects count
                cursor.execute('SELECT COUNT(*) as count FROM projects WHERE featured = 1')
                stats['featured_projects'] = cursor.fetchone()['count']
                
                return stats
                
        except sqlite3.Error as e:
            logger.error(f"Error fetching stats: {e}")
            return {}
    
    # User Operations
    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """Get user by username"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
                row = cursor.fetchone()
                return dict(row) if row else None
                
        except sqlite3.Error as e:
            logger.error(f"Error fetching user {username}: {e}")
            return None
    
    def update_user_last_login(self, user_id: int):
        """Update user's last login timestamp"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute('''
                    UPDATE users 
                    SET last_login = CURRENT_TIMESTAMP 
                    WHERE id = ?
                ''', (user_id,))
                
        except sqlite3.Error as e:
            logger.error(f"Error updating user last login: {e}")
    
    # Settings Operations
    def get_setting(self, key: str) -> Optional[str]:
        """Get setting value by key"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute('SELECT value FROM settings WHERE key = ?', (key,))
                row = cursor.fetchone()
                return row['value'] if row else None
                
        except sqlite3.Error as e:
            logger.error(f"Error getting setting {key}: {e}")
            return None
    
    def update_setting(self, key: str, value: str) -> bool:
        """Update setting value"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute('''
                    UPDATE settings 
                    SET value = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE key = ?
                ''', (value, key))
                
                return cursor.rowcount > 0
                
        except sqlite3.Error as e:
            logger.error(f"Error updating setting {key}: {e}")
            return False
    
    # Utility Methods
    def check_connection(self) -> bool:
        """Check database connection"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute("SELECT 1")
                return True
        except sqlite3.Error:
            return False
    
    def backup_database(self, backup_path: str) -> bool:
        """Create database backup"""
        try:
            import shutil
            shutil.copy2(self.db_path, backup_path)
            logger.info(f"Database backed up to: {backup_path}")
            return True
        except Exception as e:
            logger.error(f"Error backing up database: {e}")
            return False
    
    def optimize_database(self):
        """Optimize database performance"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute('VACUUM')
                cursor.execute('ANALYZE')
                logger.info("Database optimized")
        except sqlite3.Error as e:
            logger.error(f"Error optimizing database: {e}")
    
    def get_database_info(self) -> Dict[str, Any]:
        """Get database information"""
        try:
            with self.get_cursor() as cursor:
                info = {}
                
                # Table sizes
                tables = ['enquiries', 'subscribers', 'projects', 'analytics', 'users', 'settings']
                for table in tables:
                    cursor.execute(f'SELECT COUNT(*) as count FROM {table}')
                    info[f'{table}_count'] = cursor.fetchone()['count']
                
                # Database size
                import os
                info['database_size'] = os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0
                
                # Last backup (check if backup exists)
                backup_file = f"{self.db_path}.backup"
                if os.path.exists(backup_file):
                    info['last_backup'] = os.path.getmtime(backup_file)
                    info['backup_size'] = os.path.getsize(backup_file)
                else:
                    info['last_backup'] = None
                    info['backup_size'] = 0
                
                return info
                
        except Exception as e:
            logger.error(f"Error getting database info: {e}")
            return {}