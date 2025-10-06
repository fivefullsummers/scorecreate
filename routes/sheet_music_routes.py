"""
Sheet Music Routes
API endpoints for sheet music generation
"""

import logging
from flask import Blueprint, request, jsonify
from services.sheet_music_controller import sheet_music_controller

logger = logging.getLogger(__name__)

# Create blueprint
sheet_music_bp = Blueprint('sheet_music', __name__, url_prefix='/api/sheet-music')


@sheet_music_bp.route('/generate', methods=['POST'])
def generate_sheet_music():
    """
    Generate sheet music based on provided parameters
    
    Request Body:
    {
        "instruments": ["piano", "guitar", "bass"],
        "mood": "happy",
        "style": "jazz",
        "key": "C",
        "time_signature": "4/4",
        "tempo": 120,
        "complexity": "intermediate",
        "duration_bars": 16,
        "additional_instructions": "Make it swing"
    }
    
    Response:
    {
        "success": true,
        "data": {
            "title": "Generated composition",
            "tempo": 120,
            "instruments": {...},
            "metadata": {...}
        },
        "message": "Sheet music generated successfully"
    }
    """
    
    try:
        # Get request data
        request_data = request.get_json()
        
        if not request_data:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request body must be valid JSON',
                    'status': 400
                }
            }), 400
        
        logger.info(f"Sheet music generation request received: {request_data}")
        
        # Generate sheet music
        result = sheet_music_controller.generate_sheet_music(request_data)
        
        if result['success']:
            return jsonify(result), 200
        else:
            # Return appropriate error status based on error type
            error_code = result['error'].get('code', 'GENERATION_ERROR')
            status_code = 400
            
            if error_code == 'VALIDATION_ERROR':
                status_code = 422
            elif error_code == 'GENERATION_ERROR':
                status_code = 500
            
            return jsonify(result), status_code
            
    except Exception as e:
        logger.error(f"Unexpected error in generate_sheet_music: {e}")
        return jsonify({
            'success': False,
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'An unexpected error occurred',
                'status': 500
            }
        }), 500


@sheet_music_bp.route('/options', methods=['GET'])
def get_generation_options():
    """
    Get available options for sheet music generation
    
    Response:
    {
        "instruments": [...],
        "moods": [...],
        "styles": [...],
        "keys": [...],
        "time_signatures": [...],
        "complexity_levels": [...],
        "defaults": {...}
    }
    """
    
    try:
        options = sheet_music_controller.get_available_options()
        
        return jsonify({
            'success': True,
            'data': options,
            'message': 'Available options retrieved successfully'
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting generation options: {e}")
        return jsonify({
            'success': False,
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'Failed to retrieve options',
                'status': 500
            }
        }), 500


@sheet_music_bp.route('/validate', methods=['POST'])
def validate_parameters():
    """
    Validate sheet music generation parameters without generating
    
    Request Body:
    {
        "instruments": ["piano", "guitar"],
        "mood": "happy",
        "style": "jazz",
        "key": "C",
        "time_signature": "4/4",
        "complexity": "intermediate",
        "duration_bars": 16
    }
    
    Response:
    {
        "success": true,
        "valid": true,
        "errors": [],
        "warnings": []
    }
    """
    
    try:
        request_data = request.get_json()
        
        if not request_data:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'INVALID_REQUEST',
                    'message': 'Request body must be valid JSON',
                    'status': 400
                }
            }), 400
        
        # Extract parameters
        params = sheet_music_controller._extract_parameters(request_data)
        
        # Validate parameters
        validation_result = sheet_music_controller._get_llm_service().validate_parameters(
            instruments=params['instruments'],
            mood=params['mood'],
            style=params['style'],
            key=params['key'],
            time_signature=params['time_signature'],
            complexity=params['complexity'],
            duration_bars=params['duration_bars']
        )
        
        return jsonify({
            'success': True,
            'valid': validation_result['valid'],
            'errors': validation_result['errors'],
            'warnings': validation_result['warnings'],
            'message': 'Parameters validated successfully'
        }), 200
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': str(e),
                'status': 422
            }
        }), 422
        
    except Exception as e:
        logger.error(f"Error validating parameters: {e}")
        return jsonify({
            'success': False,
            'error': {
                'code': 'INTERNAL_ERROR',
                'message': 'Failed to validate parameters',
                'status': 500
            }
        }), 500


@sheet_music_bp.route('/health', methods=['GET'])
def health_check():
    """Health check for sheet music service"""
    
    try:
        # Check if OpenAI API key is configured
        from services.llm_service import get_llm_service
        llm_service = get_llm_service()
        api_key_configured = bool(llm_service.api_key)
        
        return jsonify({
            'status': 'healthy',
            'service': 'Sheet Music Generation',
            'openai_configured': api_key_configured,
            'model': llm_service.model,
            'message': 'Sheet music service is operational'
        }), 200
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({
            'status': 'unhealthy',
            'service': 'Sheet Music Generation',
            'error': str(e),
            'message': 'Sheet music service is not operational'
        }), 500


# Error handlers for the blueprint
@sheet_music_bp.errorhandler(404)
def not_found(error):
    """Handle 404 errors within the blueprint"""
    return jsonify({
        'success': False,
        'error': {
            'code': 'NOT_FOUND',
            'message': 'Sheet music endpoint not found',
            'status': 404
        }
    }), 404


@sheet_music_bp.errorhandler(405)
def method_not_allowed(error):
    """Handle 405 errors within the blueprint"""
    return jsonify({
        'success': False,
        'error': {
            'code': 'METHOD_NOT_ALLOWED',
            'message': 'HTTP method not allowed for this endpoint',
            'status': 405
        }
    }), 405
