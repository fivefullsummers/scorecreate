"""
ScoreCreate - Collaborative Music Generation Platform
Main Flask Application
"""

import os
import logging
from datetime import datetime
from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import routes (will be created in subsequent phases)
# from routes.session_routes import session_bp
# from routes.instrumentalist_routes import instrumentalist_bp
# from routes.listener_routes import listener_bp
from routes.sheet_music_routes import sheet_music_bp

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def create_app():
    """Application factory pattern"""
    
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['DEBUG'] = os.getenv('FLASK_DEBUG', 'True') == 'True'
    app.config['SESSION_TIMEOUT'] = int(os.getenv('SESSION_TIMEOUT', 3600))
    app.config['DEFAULT_SUBMISSION_TIMEOUT'] = int(os.getenv('DEFAULT_SUBMISSION_TIMEOUT', 300))
    app.config['MAX_INSTRUMENTALISTS'] = int(os.getenv('MAX_INSTRUMENTALISTS', 10))
    app.config['MAX_LISTENERS'] = int(os.getenv('MAX_LISTENERS', 20))
    app.config['OPENAI_API_KEY'] = os.getenv('OPENAI_API_KEY')
    
    # CORS configuration
    cors_origins = os.getenv('CORS_ORIGINS', '*')
    if cors_origins == '*':
        CORS(app)
    else:
        CORS(app, origins=cors_origins.split(','))
    
    # Log configuration
    logger.info("=" * 50)
    logger.info("ScoreCreate API Starting")
    logger.info(f"Environment: {os.getenv('FLASK_ENV', 'development')}")
    logger.info(f"Debug Mode: {app.config['DEBUG']}")
    logger.info(f"Session Timeout: {app.config['SESSION_TIMEOUT']}s")
    logger.info(f"OpenAI API Key Configured: {'Yes' if app.config['OPENAI_API_KEY'] else 'No'}")
    logger.info("=" * 50)
    
    # Health check endpoint
    @app.route('/api/health', methods=['GET'])
    def health_check():
        """Health check endpoint for monitoring and Docker"""
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'version': '1.0.0',
            'service': 'ScoreCreate API'
        }), 200
    
    # Root endpoint
    @app.route('/', methods=['GET'])
    def root():
        """Root endpoint with API information"""
        return jsonify({
            'name': 'ScoreCreate API',
            'version': '1.0.0',
            'description': 'Collaborative Music Generation Platform',
            'endpoints': {
                'health': '/api/health',
                'sessions': '/api/session/*',
                'instrumentalists': '/api/session/<id>/instrumentalist/*',
                'listeners': '/api/session/<id>/listener/*'
            },
            'documentation': 'See API_DOCUMENTATION.md',
            'status': 'running'
        }), 200
    
    # API root endpoint
    @app.route('/api', methods=['GET'])
    def api_root():
        """API root endpoint"""
        return jsonify({
            'message': 'ScoreCreate API v1.0',
            'status': 'active',
            'endpoints': {
                'health': '/api/health',
                'create_session': 'POST /api/session/create',
                'get_session': 'GET /api/session/<session_id>',
                'session_status': 'GET /api/session/<session_id>/status',
                'generate_sheet_music': 'POST /api/sheet-music/generate',
                'sheet_music_options': 'GET /api/sheet-music/options'
            }
        }), 200
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 errors"""
        return jsonify({
            'error': {
                'code': 'NOT_FOUND',
                'message': 'The requested resource was not found',
                'status': 404
            }
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors"""
        logger.error(f"Internal error: {error}")
        return jsonify({
            'error': {
                'code': 'INTERNAL_SERVER_ERROR',
                'message': 'An internal server error occurred',
                'status': 500
            }
        }), 500
    
    @app.errorhandler(400)
    def bad_request(error):
        """Handle 400 errors"""
        return jsonify({
            'error': {
                'code': 'BAD_REQUEST',
                'message': str(error),
                'status': 400
            }
        }), 400
    
    # Register blueprints (will be uncommented as routes are created)
    # app.register_blueprint(session_bp, url_prefix='/api/session')
    # app.register_blueprint(instrumentalist_bp, url_prefix='/api/session')
    # app.register_blueprint(listener_bp, url_prefix='/api/session')
    app.register_blueprint(sheet_music_bp)
    
    # Request logging middleware
    @app.before_request
    def log_request():
        """Log incoming requests"""
        logger.info(f"{request.method} {request.path} - {request.remote_addr}")
    
    @app.after_request
    def log_response(response):
        """Log outgoing responses"""
        logger.info(f"{request.method} {request.path} - {response.status_code}")
        return response
    
    return app


# Create the Flask app
app = create_app()


if __name__ == '__main__':
    # Ensure logs directory exists
    os.makedirs('logs', exist_ok=True)
    os.makedirs('generated_sheets', exist_ok=True)
    
    # Get configuration from environment
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'True') == 'True'
    
    # Run the application
    logger.info(f"Starting server on {host}:{port}")
    app.run(
        host=host,
        port=port,
        debug=debug
    )

