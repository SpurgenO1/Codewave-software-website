#!/usr/bin/env python3
"""
CodeWave Technologies - Backend Application
Main Flask application for API endpoints
"""

from flask import Flask, request, jsonify, send_from_directory, g
from flask_cors import CORS
import os
import json
from datetime import datetime, timedelta
import logging
from werkzeug.utils import secure_filename
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import threading
import time

# Import database module
from database.database import Database
from config import Config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app FIRST
app = Flask(__name__)
app.config.from_object(Config)
@app.before_request
def start_request_timer():
    if hasattr(g, 'start_time'):
        pass  # Already set
    else:
        g.start_time = time.time()

@app.after_request
def log_all_requests(response):
    duration = getattr(g, 'start_time', None)
    if duration is not None:
        duration = round(time.time() - duration, 4)
    else:
        duration = 0.0

    log_data = {
        "method": request.method,
        "path": request.path,
        "status": response.status_code,
        "ip": request.remote_addr,
        "duration": f"{duration}s"
    }

    if response.status_code >= 500:
        logger.error(log_data)
    elif response.status_code >= 400:
        logger.warning(log_data)
    else:
        logger.info(log_data)

    return response

CORS(app, resources={
    r"/api/*": {
        "origins": app.config['CORS_ORIGINS'],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# Initialize database
db = Database(app.config['DATABASE_PATH'])

# Import and register API blueprint AFTER app is created
try:
    from routes.api import api_bp
    app.register_blueprint(api_bp)
    logger.info("✅ API blueprint registered successfully")
except ImportError as e:
    logger.error(f"❌ Failed to import API blueprint: {e}")
except Exception as e:
    logger.error(f"❌ Failed to register API blueprint: {e}")

# Email configuration
class EmailService:
    def __init__(self, app):
        self.app = app
        self.smtp_server = app.config['MAIL_SERVER']
        self.smtp_port = app.config['MAIL_PORT']
        self.smtp_username = app.config['MAIL_USERNAME']
        self.smtp_password = app.config['MAIL_PASSWORD']
        self.sender_email = app.config['MAIL_DEFAULT_SENDER']
    
    def send_contact_notification(self, enquiry_data):
        """Send notification email for new enquiry"""
        try:
            # Email to admin
            admin_msg = MIMEMultipart('alternative')
            admin_msg['Subject'] = f"New Contact Form Submission - {enquiry_data['name']}"
            admin_msg['From'] = self.sender_email
            admin_msg['To'] = 'hello@codewave.tech'
            
            html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background: linear-gradient(135deg, #2563eb, #8b5cf6); color: white; padding: 20px; text-align: center; border-radius: 5px 5px 0 0; }}
                    .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 5px 5px; }}
                    .detail {{ margin-bottom: 15px; }}
                    .label {{ font-weight: bold; color: #2563eb; }}
                    .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee; color: #666; font-size: 12px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>New Contact Form Submission</h1>
                    </div>
                    <div class="content">
                        <div class="detail"><span class="label">Name:</span> {enquiry_data['name']}</div>
                        <div class="detail"><span class="label">Email:</span> {enquiry_data['email']}</div>
                        <div class="detail"><span class="label">Phone:</span> {enquiry_data.get('phone', 'Not provided')}</div>
                        <div class="detail"><span class="label">Company:</span> {enquiry_data.get('company', 'Not provided')}</div>
                        <div class="detail"><span class="label">Service:</span> {enquiry_data.get('service', 'Not specified')}</div>
                        <div class="detail"><span class="label">Budget:</span> {enquiry_data.get('budget', 'Not specified')}</div>
                        <div class="detail"><span class="label">Message:</span><br>{enquiry_data['message']}</div>
                        <div class="detail"><span class="label">Timestamp:</span> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
                        <div class="footer">
                            <p>This is an automated message from CodeWave Technologies contact form.</p>
                            <p>Enquiry ID: {enquiry_data.get('enquiry_id', 'N/A')}</p>
                        </div>
                    </div>
                </div>
            </body>
            </html>
            """
            
            admin_msg.attach(MIMEText(html, 'html'))
            
            # Email to user (confirmation)
            user_msg = MIMEMultipart('alternative')
            user_msg['Subject'] = "Thank You for Contacting CodeWave Technologies"
            user_msg['From'] = self.sender_email
            user_msg['To'] = enquiry_data['email']
            
            user_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background: linear-gradient(135deg, #2563eb, #8b5cf6); color: white; padding: 20px; text-align: center; border-radius: 5px 5px 0 0; }}
                    .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 5px 5px; }}
                    .thank-you {{ font-size: 18px; margin-bottom: 20px; }}
                    .next-steps {{ background: white; padding: 20px; border-radius: 5px; border-left: 4px solid #2563eb; margin: 20px 0; }}
                    .contact-info {{ margin-top: 30px; padding: 15px; background: #e8f4ff; border-radius: 5px; }}
                    .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee; color: #666; font-size: 12px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>Thank You for Contacting Us!</h1>
                    </div>
                    <div class="content">
                        <p class="thank-you">Dear {enquiry_data['name']},</p>
                        <p>Thank you for reaching out to CodeWave Technologies. We have received your message and our team will review it shortly.</p>
                        
                        <div class="next-steps">
                            <h3>What happens next?</h3>
                            <ul>
                                <li>Our team will review your requirements within 24 hours</li>
                                <li>We'll contact you to schedule a free consultation</li>
                                <li>We'll provide a customized proposal based on your needs</li>
                            </ul>
                        </div>
                        
                        <div class="contact-info">
                            <h3>Our Contact Information</h3>
                            <p><strong>Email:</strong> hello@codewave.tech</p>
                            <p><strong>Phone:</strong> +1 (555) 123-4567</p>
                            <p><strong>Address:</strong> 123 Innovation Drive, Tech Valley, CA 94000</p>
                        </div>
                        
                        <div class="footer">
                            <p>Best regards,<br>The CodeWave Technologies Team</p>
                            <p>This is an automated message. Please do not reply to this email.</p>
                            <p>Enquiry Reference: CW-{enquiry_data.get('enquiry_id', 'N/A')}-{datetime.now().strftime('%Y%m')}</p>
                        </div>
                    </div>
                </div>
            </body>
            </html>
            """
            
            user_msg.attach(MIMEText(user_html, 'html'))
            
            # Send emails in background thread
            def send_emails():
                with self.app.app_context():
                    try:
                        with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                            server.starttls()
                            server.login(self.smtp_username, self.smtp_password)
                            server.send_message(admin_msg)
                            server.send_message(user_msg)
                            logger.info(f"Notification emails sent for enquiry {enquiry_data.get('enquiry_id')}")
                    except Exception as e:
                        logger.error(f"Failed to send emails: {str(e)}")
            
            threading.Thread(target=send_emails).start()
            
        except Exception as e:
            logger.error(f"Error preparing email: {str(e)}")

# Initialize email service
email_service = EmailService(app)

# ============================================
# IMPORTANT: REMOVE OR COMMENT OUT DUPLICATE ROUTES
# The following routes will now be handled by api.py blueprint
# ============================================

# Remove these duplicate routes from app.py since they're in api.py:
# @app.route('/api/contact', methods=['POST'])
# @app.route('/api/newsletter', methods=['POST'])
# @app.route('/api/projects', methods=['GET'])
# @app.route('/api/projects/<int:project_id>', methods=['GET'])
# @app.route('/api/health', methods=['GET'])
# @app.route('/api/stats', methods=['GET'])
# @app.route('/api/enquiries/count', methods=['GET'])

# Keep only the routes that are NOT in api.py:

# Main route
@app.route('/')
def index():
    """Root endpoint - API information"""
    return jsonify({
        'name': 'CodeWave Technologies API',
        'version': '1.0.0',
        'status': 'online',
        'timestamp': datetime.now().isoformat(),
        'endpoints': {
            '/api/test': 'GET - Test API',
            '/api/contact': 'POST - Submit contact form',
            '/api/newsletter': 'POST - Newsletter subscription',
            '/api/projects': 'GET - Portfolio projects',
            '/api/enquiries/count': 'GET - Enquiry statistics',
            '/api/health': 'GET - Health check',
            '/api/stats': 'GET - Website statistics'
        },
        'documentation': 'https://codewave.tech/api-docs'
    })

# Admin routes (keep these in app.py since they're not in api.py)
@app.route('/api/enquiries', methods=['GET'])
def get_enquiries():
    """Get enquiries (admin only - requires authentication in production)"""
    try:
        # In production, add authentication here
        # For now, we'll implement basic API key check
        api_key = request.headers.get('X-API-Key')
        if not api_key or api_key != app.config.get('ADMIN_API_KEY', 'dev-key'):
            return jsonify({
                'success': False,
                'error': 'Unauthorized'
            }), 401
        
        limit = int(request.args.get('limit', 50))
        offset = int(request.args.get('offset', 0))
        status = request.args.get('status', None)
        
        enquiries = db.get_enquiries(limit=limit, offset=offset, status=status)
        
        return jsonify({
            'success': True,
            'enquiries': enquiries,
            'count': len(enquiries),
            'total': db.get_enquiry_count(status),
            'pagination': {
                'limit': limit,
                'offset': offset,
                'has_more': (offset + len(enquiries)) < db.get_enquiry_count(status)
            }
        })
        
    except Exception as e:
        logger.error(f'Error fetching enquiries: {str(e)}')
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

@app.route('/api/enquiries/<int:enquiry_id>', methods=['PUT'])
def update_enquiry(enquiry_id):
    """Update enquiry status"""
    try:
        api_key = request.headers.get('X-API-Key')
        if not api_key or api_key != app.config.get('ADMIN_API_KEY', 'dev-key'):
            return jsonify({
                'success': False,
                'error': 'Unauthorized'
            }), 401
        
        data = request.get_json()
        if 'status' not in data:
            return jsonify({
                'success': False,
                'error': 'Status is required'
            }), 400
        
        success = db.update_enquiry_status(enquiry_id, data['status'])
        
        if not success:
            return jsonify({
                'success': False,
                'error': 'Enquiry not found'
            }), 404
        
        return jsonify({
            'success': True,
            'message': 'Enquiry status updated successfully'
        })
        
    except Exception as e:
        logger.error(f'Error updating enquiry {enquiry_id}: {str(e)}')
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

@app.route('/api/analytics', methods=['POST'])
def track_analytics():
    """Track website analytics"""
    try:
        data = request.get_json()
        
        analytics_data = {
            'page_url': data.get('page_url', request.referrer or ''),
            'referrer': data.get('referrer', ''),
            'user_agent': request.user_agent.string,
            'ip_address': request.remote_addr,
            'timestamp': datetime.now().isoformat(),
            'event_type': data.get('event_type', 'page_view'),
            'session_id': data.get('session_id', ''),
            'user_id': data.get('user_id', ''),
            'metadata': json.dumps(data.get('metadata', {}))
        }
        
        # Save analytics
        analytics_id = db.save_analytics(analytics_data)
        
        return jsonify({
            'success': True,
            'message': 'Analytics tracked successfully',
            'analytics_id': analytics_id
        })
        
    except Exception as e:
        logger.error(f'Error tracking analytics: {str(e)}')
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file uploads"""
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No file uploaded'
            }), 400
        
        file = request.files['file']
        
        # Check if filename is empty
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400
        
        # Validate file type
        if not allowed_file(file.filename):
            return jsonify({
                'success': False,
                'error': 'File type not allowed'
            }), 400
        
        # Secure filename
        filename = secure_filename(file.filename)
        
        # Generate unique filename
        from uuid import uuid4
        unique_filename = f"{uuid4().hex}_{filename}"
        
        # Save file
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(file_path)
        
        # Get file info
        file_size = os.path.getsize(file_path)
        
        return jsonify({
            'success': True,
            'message': 'File uploaded successfully',
            'file': {
                'filename': unique_filename,
                'original_name': filename,
                'size': file_size,
                'path': f"/uploads/{unique_filename}",
                'url': f"{request.host_url}uploads/{unique_filename}"
            }
        })
        
    except Exception as e:
        logger.error(f'Error uploading file: {str(e)}')
        return jsonify({
            'success': False,
            'error': 'Internal server error'
        }), 500

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serve uploaded files"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# Error handlers
@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'success': False,
        'error': 'Endpoint not found',
        'path': request.path
    }), 404

@app.errorhandler(405)
def method_not_allowed(error):
    """Handle 405 errors"""
    return jsonify({
        'success': False,
        'error': 'Method not allowed',
        'allowed_methods': error.valid_methods
    }), 405

@app.errorhandler(429)
def rate_limit_exceeded(error):
    """Handle 429 errors"""
    return jsonify({
        'success': False,
        'error': 'Rate limit exceeded. Please try again later.'
    }), 429

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f'Internal server error: {str(error)}')
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500

# Application startup
def initialize_app():
    """Initialize application"""
    with app.app_context():
        try:
            # Create database tables
            db.create_tables()
            
            # Create uploads directory
            if not os.path.exists(app.config['UPLOAD_FOLDER']):
                os.makedirs(app.config['UPLOAD_FOLDER'])
            
            logger.info("✅ Application initialized successfully")
        except Exception as e:
            logger.error(f"❌ Failed to initialize application: {e}")

# Initialize application
initialize_app()

if __name__ == '__main__':
    # Run the application
    logger.info(f"🚀 Starting CodeWave Technologies API on {app.config['HOST']}:{app.config['PORT']}")
    logger = logging.getLogger("api-logger")

    app.run(
        host=app.config['HOST'],
        port=app.config['PORT'],
        debug=app.config['DEBUG']
    )