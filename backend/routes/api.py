"""
API Routes for CodeWave Technologies
This file should be placed in the routes/ directory
"""

from flask import Blueprint, request, jsonify, current_app
from datetime import datetime, timedelta
import json
import re
import logging
import os
import sys

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Try to import database module
try:
    from database.database import Database
    DATABASE_AVAILABLE = True
except ImportError:
    DATABASE_AVAILABLE = False
    print("Warning: Database module not found, running in simulation mode")

# Configure logging
logger = logging.getLogger(__name__)

# Create blueprint
api_bp = Blueprint('api', __name__, url_prefix='/api')

# Rate limiting storage
rate_limit_data = {}

def rate_limit(max_requests=10, time_window=60):
    """Rate limiting decorator"""
    def decorator(f):
        from functools import wraps
        @wraps(f)
        def decorated_function(*args, **kwargs):
            client_ip = request.remote_addr
            current_time = datetime.now()
            
            # Clean old entries
            to_remove = []
            for ip, (count, timestamp) in rate_limit_data.items():
                if current_time - timestamp > timedelta(seconds=time_window):
                    to_remove.append(ip)
            
            for ip in to_remove:
                del rate_limit_data[ip]
            
            # Check rate limit
            if client_ip in rate_limit_data:
                count, timestamp = rate_limit_data[client_ip]
                if count >= max_requests:
                    if current_time - timestamp < timedelta(seconds=time_window):
                        return jsonify({
                            'success': False,
                            'error': 'Rate limit exceeded. Please try again later.'
                        }), 429
            
            # Update rate limit data
            if client_ip not in rate_limit_data:
                rate_limit_data[client_ip] = [1, current_time]
            else:
                rate_limit_data[client_ip][0] += 1
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def get_db():
    """Get database connection from app context"""
    if DATABASE_AVAILABLE:
        db_path = current_app.config.get('DATABASE_PATH', '../database/codewave.db')
        try:
            return Database(db_path)
        except Exception as e:
            logger.error(f"Failed to connect to database: {str(e)}")
            return None
    return None

def validate_email(email):
    """Validate email format"""
    email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(email_regex, str(email).strip())

# ==================== API ROUTES ====================

@api_bp.route('/test', methods=['GET'])
def test_api():
    """Test API endpoint"""
    return jsonify({
        'status': 'success',
        'message': 'CodeWave Technologies API is working',
        'version': '1.0.0',
        'timestamp': datetime.now().isoformat(),
        'database': 'available' if DATABASE_AVAILABLE else 'simulation'
    })

@api_bp.route('/contact', methods=['POST'])
def submit_contact():
    """Handle contact form submissions"""
    try:
        # Validate content type
        if not request.is_json:
            logger.error("Invalid content type")
            return jsonify({
                'success': False,
                'error': 'Content-Type must be application/json'
            }), 400
        
        data = request.get_json()
        logger.info(f"Received contact form data: {data}")
        
        # Validate required fields
        required_fields = ['name', 'email', 'message']
        for field in required_fields:
            if field not in data or not str(data[field]).strip():
                logger.error(f"Missing required field: {field}")
                return jsonify({
                    'success': False,
                    'error': f'{field} is required'
                }), 400
        
        # Validate email format
        email = str(data['email']).strip().lower()
        if not validate_email(email):
            logger.error(f"Invalid email format: {email}")
            return jsonify({
                'success': False,
                'error': 'Invalid email format'
            }), 400
        
        # Prepare contact data
        contact_data = {
            'name': str(data['name']).strip(),
            'email': email,
            'phone': str(data.get('phone', '')).strip(),
            'company': str(data.get('company', '')).strip(),
            'service': str(data.get('service', 'General Inquiry')).strip(),
            'budget': str(data.get('budget', '')).strip(),
            'message': str(data['message']).strip(),
            'newsletter': bool(data.get('newsletter', False)),
            'ip_address': request.remote_addr,
            'user_agent': request.user_agent.string,
            'timestamp': datetime.now().isoformat(),
            'source': 'website_contact_form'
        }
        
        # Validate field lengths
        if len(contact_data['name']) < 2 or len(contact_data['name']) > 100:
            return jsonify({
                'success': False,
                'error': 'Name must be between 2 and 100 characters'
            }), 400
        
        if len(contact_data['message']) < 10 or len(contact_data['message']) > 2000:
            return jsonify({
                'success': False,
                'error': 'Message must be between 10 and 2000 characters'
            }), 400
        
        # Save to database if available
        db = get_db()
        enquiry_id = None
        
        if db:
            try:
                # Create tables if they don't exist
                db.create_tables()
                
                # Save enquiry
                with db.get_cursor() as cursor:
                    cursor.execute('''
                        INSERT INTO enquiries (
                            name, email, phone, company, service, budget, 
                            message, newsletter, ip_address, user_agent, 
                            status, source, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        contact_data['name'],
                        contact_data['email'],
                        contact_data['phone'],
                        contact_data['company'],
                        contact_data['service'],
                        contact_data['budget'],
                        contact_data['message'],
                        1 if contact_data['newsletter'] else 0,
                        contact_data['ip_address'],
                        contact_data['user_agent'],
                        'new',
                        contact_data['source'],
                        contact_data['timestamp']
                    ))
                    db.connection.commit()
                    enquiry_id = cursor.lastrowid
                    contact_data['enquiry_id'] = enquiry_id
                
                # Save to newsletter if requested
                if contact_data['newsletter']:
                    try:
                        with db.get_cursor() as cursor:
                            cursor.execute('''
                                INSERT OR IGNORE INTO subscribers (email, source, subscribed_at, active)
                                VALUES (?, ?, ?, 1)
                            ''', (
                                contact_data['email'],
                                'contact_form',
                                contact_data['timestamp']
                            ))
                            db.connection.commit()
                    except Exception as e:
                        logger.warning(f"Could not save to newsletter: {str(e)}")
                
                logger.info(f"Enquiry saved to database: ID {enquiry_id}")
                
            except Exception as db_error:
                logger.error(f"Database error: {str(db_error)}")
                # Continue without database
        else:
            # Simulation mode - just log
            logger.info(f"Contact form submission (simulation): {contact_data['email']}")
            enquiry_id = 'sim-' + datetime.now().strftime('%Y%m%d%H%M%S')
            contact_data['enquiry_id'] = enquiry_id
        
        # Log the submission
        logger.info(f'New contact form submission from {contact_data["email"]} (ID: {enquiry_id or "no-db"})')
        
        return jsonify({
            'success': True,
            'message': 'Thank you! Your message has been sent successfully.',
            'enquiry_id': enquiry_id,
            'data': {
                'name': contact_data['name'],
                'email': contact_data['email'],
                'timestamp': contact_data['timestamp']
            },
            'database': 'connected' if db else 'simulation'
        })
        
    except Exception as e:
        logger.error(f'Error processing contact form: {str(e)}')
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': 'Unable to process your request. Please try again later.'
        }), 500

@api_bp.route('/newsletter', methods=['POST'])
@rate_limit(max_requests=3, time_window=300)
def subscribe_newsletter():
    """Handle newsletter subscriptions"""
    try:
        if not request.is_json:
            return jsonify({
                'success': False,
                'error': 'Content-Type must be application/json'
            }), 400
        
        data = request.get_json()
        
        if 'email' not in data or not str(data['email']).strip():
            return jsonify({
                'success': False,
                'error': 'Email is required'
            }), 400
        
        email = str(data['email']).strip().lower()
        
        # Validate email format
        if not validate_email(email):
            return jsonify({
                'success': False,
                'error': 'Invalid email format'
            }), 400
        
        # Check if already subscribed (in database if available)
        db = get_db()
        subscriber_id = None
        
        if db:
            try:
                # Create tables if they don't exist
                db.create_tables()
                
                with db.get_cursor() as cursor:
                    # Check if already subscribed
                    cursor.execute(
                        'SELECT id FROM subscribers WHERE email = ? AND active = 1',
                        (email,)
                    )
                    existing = cursor.fetchone()
                    
                    if existing:
                        return jsonify({
                            'success': True,
                            'message': 'You are already subscribed to our newsletter!',
                            'already_subscribed': True,
                            'subscriber_id': existing['id']
                        })
                    
                    # Add new subscriber
                    cursor.execute('''
                        INSERT INTO subscribers (email, source, subscribed_at, active)
                        VALUES (?, ?, ?, 1)
                    ''', (email, 'newsletter_form', datetime.now().isoformat(), 1))
                    db.connection.commit()
                    subscriber_id = cursor.lastrowid
                
                logger.info(f"Newsletter subscription saved to database: {email} (ID: {subscriber_id})")
                
            except Exception as db_error:
                logger.error(f"Database error for newsletter: {str(db_error)}")
                # Continue in simulation mode
        else:
            # Simulation mode
            logger.info(f"Newsletter subscription (simulation): {email}")
            subscriber_id = 'sim-' + datetime.now().strftime('%Y%m%d%H%M%S')
        
        logger.info(f'New newsletter subscription: {email} (ID: {subscriber_id or "no-db"})')
        
        return jsonify({
            'success': True,
            'message': 'Successfully subscribed to newsletter!',
            'subscriber_id': subscriber_id,
            'data': {'email': email},
            'database': 'connected' if db and subscriber_id else 'simulation'
        })
        
    except Exception as e:
        logger.error(f'Error processing newsletter subscription: {str(e)}')
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

@api_bp.route('/enquiries/count', methods=['GET'])
def get_enquiries_count():
    """Get enquiries count by status"""
    try:
        status = request.args.get('status', None)
        db = get_db()
        
        if not db:
            return jsonify({
                'success': True,
                'count': 0,
                'status': status or 'all',
                'database': 'simulation'
            })
        
        try:
            with db.get_cursor() as cursor:
                if status:
                    cursor.execute(
                        'SELECT COUNT(*) as count FROM enquiries WHERE status = ?',
                        (status,)
                    )
                else:
                    cursor.execute('SELECT COUNT(*) as count FROM enquiries')
                
                result = cursor.fetchone()
                count = result['count'] if result else 0
            
            return jsonify({
                'success': True,
                'count': count,
                'status': status or 'all',
                'database': 'connected'
            })
            
        except Exception as db_error:
            logger.error(f"Database error getting count: {str(db_error)}")
            return jsonify({
                'success': True,
                'count': 0,
                'status': status or 'all',
                'database': 'error'
            })
        
    except Exception as e:
        logger.error(f'Error getting enquiries count: {str(e)}')
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

@api_bp.route('/projects', methods=['GET'])
def get_projects():
    """Get portfolio projects"""
    try:
        featured_only = request.args.get('featured', 'false').lower() == 'true'
        limit = min(int(request.args.get('limit', 12)), 100)  # Max 100
        offset = max(int(request.args.get('offset', 0)), 0)
        
        db = get_db()
        
        if not db:
            # Return sample data for simulation
            sample_projects = [
                {
                    'id': 1,
                    'title': 'Sample Project 1',
                    'description': 'This is a sample project for demonstration.',
                    'client': 'Sample Client',
                    'category': 'Web Development',
                    'technologies': ['React', 'Node.js', 'MongoDB'],
                    'image_url': 'https://via.placeholder.com/600x400',
                    'project_url': '#',
                    'featured': True,
                    'created_at': datetime.now().isoformat()
                },
                {
                    'id': 2,
                    'title': 'Sample Project 2',
                    'description': 'Another sample project for testing.',
                    'client': 'Test Client',
                    'category': 'Mobile App',
                    'technologies': ['Flutter', 'Firebase'],
                    'image_url': 'https://via.placeholder.com/600x400',
                    'project_url': '#',
                    'featured': False,
                    'created_at': datetime.now().isoformat()
                }
            ]
            
            # Filter featured if requested
            if featured_only:
                projects = [p for p in sample_projects if p['featured']]
            else:
                projects = sample_projects
            
            # Apply pagination
            projects = projects[offset:offset + limit]
            
            return jsonify({
                'success': True,
                'projects': projects,
                'count': len(projects),
                'total': len(sample_projects),
                'pagination': {
                    'limit': limit,
                    'offset': offset,
                    'has_more': (offset + len(projects)) < len(sample_projects)
                },
                'database': 'simulation'
            })
        
        try:
            with db.get_cursor() as cursor:
                if featured_only:
                    cursor.execute('''
                        SELECT * FROM projects 
                        WHERE featured = 1 
                        ORDER BY created_at DESC 
                        LIMIT ? OFFSET ?
                    ''', (limit, offset))
                else:
                    cursor.execute('''
                        SELECT * FROM projects 
                        ORDER BY created_at DESC 
                        LIMIT ? OFFSET ?
                    ''', (limit, offset))
                
                projects = []
                for row in cursor.fetchall():
                    project = dict(row)
                    # Parse JSON fields if they exist
                    if project.get('technologies'):
                        try:
                            project['technologies'] = json.loads(project['technologies'])
                        except:
                            project['technologies'] = []
                    if project.get('results'):
                        try:
                            project['results'] = json.loads(project['results'])
                        except:
                            project['results'] = {}
                    
                    # Ensure all required fields exist
                    project.setdefault('category', 'Uncategorized')
                    project.setdefault('technologies', [])
                    project.setdefault('results', {})
                    
                    projects.append(project)
                
                # Get total count
                if featured_only:
                    cursor.execute('SELECT COUNT(*) as count FROM projects WHERE featured = 1')
                else:
                    cursor.execute('SELECT COUNT(*) as count FROM projects')
                
                result = cursor.fetchone()
                total = result['count'] if result else 0
            
            return jsonify({
                'success': True,
                'projects': projects,
                'count': len(projects),
                'total': total,
                'pagination': {
                    'limit': limit,
                    'offset': offset,
                    'has_more': (offset + len(projects)) < total
                },
                'database': 'connected'
            })
            
        except Exception as db_error:
            logger.error(f"Database error getting projects: {str(db_error)}")
            # Fall back to simulation mode
            return get_projects()  # This will return sample data
        
    except Exception as e:
        logger.error(f'Error fetching projects: {str(e)}')
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

@api_bp.route('/projects/<int:project_id>', methods=['GET'])
def get_project_by_id(project_id):
    """Get single project by ID"""
    try:
        db = get_db()
        
        if not db:
            # Return sample project
            sample_project = {
                'id': project_id,
                'title': f'Sample Project {project_id}',
                'description': f'This is a sample project with ID {project_id} for demonstration.',
                'client': 'Sample Client',
                'category': 'Web Development',
                'technologies': ['React', 'Node.js', 'MongoDB'],
                'image_url': 'https://via.placeholder.com/800x500',
                'project_url': '#',
                'featured': True,
                'created_at': datetime.now().isoformat(),
                'challenges': 'Sample challenges faced during development.',
                'solution': 'Sample solution implemented.',
                'results': {'improvement': '50% faster load times'}
            }
            
            return jsonify({
                'success': True,
                'project': sample_project,
                'database': 'simulation'
            })
        
        try:
            with db.get_cursor() as cursor:
                cursor.execute('SELECT * FROM projects WHERE id = ?', (project_id,))
                row = cursor.fetchone()
                
                if not row:
                    return jsonify({
                        'success': False,
                        'error': 'Project not found'
                    }), 404
                
                project = dict(row)
                
                # Parse JSON fields if they exist
                if project.get('technologies'):
                    try:
                        project['technologies'] = json.loads(project['technologies'])
                    except:
                        project['technologies'] = []
                if project.get('results'):
                    try:
                        project['results'] = json.loads(project['results'])
                    except:
                        project['results'] = {}
                
                return jsonify({
                    'success': True,
                    'project': project,
                    'database': 'connected'
                })
                
        except Exception as db_error:
            logger.error(f"Database error getting project {project_id}: {str(db_error)}")
            return jsonify({
                'success': False,
                'error': 'Database error'
            }), 500
        
    except Exception as e:
        logger.error(f'Error fetching project {project_id}: {str(e)}')
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        db = get_db()
        db_status = False
        
        if db:
            try:
                db_status = db.check_connection()
            except:
                db_status = False
        
        # Get basic system info
        import platform
        import psutil
        
        system_info = {
            'platform': platform.platform(),
            'python_version': platform.python_version(),
            'hostname': platform.node(),
            'processor': platform.processor()
        }
        
        # Get memory usage
        memory = psutil.virtual_memory()
        
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'services': {
                'database': 'connected' if db_status else 'disconnected',
                'api': 'running',
                'memory_usage': f'{memory.percent}%'
            },
            'system': system_info,
            'version': '1.0.0'
        })
        
    except Exception as e:
        logger.error(f'Health check failed: {str(e)}')
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@api_bp.route('/stats', methods=['GET'])
def get_stats():
    """Get website statistics"""
    try:
        days = min(int(request.args.get('days', 7)), 365)  # Max 365 days
        start_date = datetime.now() - timedelta(days=days)
        
        db = get_db()
        
        if not db:
            # Return sample stats for simulation
            stats = {
                'enquiries': {
                    'total': 42,
                    'new': 5,
                    'in_progress': 3,
                    'completed': 34
                },
                'projects': {
                    'total': 15,
                    'featured': 6,
                    'by_category': {
                        'Web Development': 8,
                        'Mobile App': 4,
                        'UI/UX Design': 3
                    }
                },
                'subscribers': {
                    'total': 156,
                    'active': 148,
                    'inactive': 8
                },
                'time_range': {
                    'days': days,
                    'start_date': start_date.isoformat(),
                    'end_date': datetime.now().isoformat()
                }
            }
            
            return jsonify({
                'success': True,
                'stats': stats,
                'database': 'simulation'
            })
        
        try:
            stats = {
                'enquiries': {},
                'projects': {},
                'subscribers': {},
                'time_range': {
                    'days': days,
                    'start_date': start_date.isoformat(),
                    'end_date': datetime.now().isoformat()
                }
            }
            
            with db.get_cursor() as cursor:
                # Enquiry stats
                cursor.execute('SELECT COUNT(*) as total FROM enquiries')
                stats['enquiries']['total'] = cursor.fetchone()['total']
                
                cursor.execute("SELECT COUNT(*) as count FROM enquiries WHERE status = 'new'")
                stats['enquiries']['new'] = cursor.fetchone()['count']
                
                cursor.execute("SELECT COUNT(*) as count FROM enquiries WHERE status = 'in_progress'")
                stats['enquiries']['in_progress'] = cursor.fetchone()['count']
                
                cursor.execute("SELECT COUNT(*) as count FROM enquiries WHERE status = 'completed'")
                stats['enquiries']['completed'] = cursor.fetchone()['count']
                
                # Project stats
                cursor.execute('SELECT COUNT(*) as total FROM projects')
                stats['projects']['total'] = cursor.fetchone()['total']
                
                cursor.execute('SELECT COUNT(*) as count FROM projects WHERE featured = 1')
                stats['projects']['featured'] = cursor.fetchone()['count']
                
                # Category stats
                cursor.execute('''
                    SELECT category, COUNT(*) as count 
                    FROM projects 
                    WHERE category IS NOT NULL AND category != ''
                    GROUP BY category
                ''')
                stats['projects']['by_category'] = {}
                for row in cursor.fetchall():
                    stats['projects']['by_category'][row['category']] = row['count']
                
                # Subscriber stats
                cursor.execute('SELECT COUNT(*) as total FROM subscribers')
                stats['subscribers']['total'] = cursor.fetchone()['total']
                
                cursor.execute('SELECT COUNT(*) as count FROM subscribers WHERE active = 1')
                stats['subscribers']['active'] = cursor.fetchone()['count']
                
                cursor.execute('SELECT COUNT(*) as count FROM subscribers WHERE active = 0')
                stats['subscribers']['inactive'] = cursor.fetchone()['count']
            
            return jsonify({
                'success': True,
                'stats': stats,
                'database': 'connected'
            })
            
        except Exception as db_error:
            logger.error(f"Database error getting stats: {str(db_error)}")
            # Fall back to simulation
            return get_stats()
        
    except Exception as e:
        logger.error(f'Error fetching stats: {str(e)}')
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

# ==================== ERROR HANDLERS ====================

@api_bp.errorhandler(404)
def api_not_found(error):
    """Handle 404 errors for API"""
    return jsonify({
        'success': False,
        'error': 'API endpoint not found',
        'path': request.path,
        'timestamp': datetime.now().isoformat()
    }), 404

@api_bp.errorhandler(405)
def api_method_not_allowed(error):
    """Handle 405 errors for API"""
    return jsonify({
        'success': False,
        'error': 'Method not allowed for this endpoint',
        'timestamp': datetime.now().isoformat()
    }), 405

@api_bp.errorhandler(429)
def api_rate_limit_exceeded(error):
    """Handle 429 errors for API"""
    return jsonify({
        'success': False,
        'error': 'Rate limit exceeded. Please try again later.',
        'timestamp': datetime.now().isoformat()
    }), 429

@api_bp.errorhandler(500)
def api_internal_error(error):
    """Handle 500 errors for API"""
    logger.error(f'API internal server error: {str(error)}')
    return jsonify({
        'success': False,
        'error': 'Internal server error',
        'timestamp': datetime.now().isoformat()
    }), 500