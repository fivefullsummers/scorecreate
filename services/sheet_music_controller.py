"""
Sheet Music Controller
Handles business logic for sheet music generation requests
"""

import logging
import os
import json
from typing import Dict, List, Optional, Any
from datetime import datetime
from services.llm_service import get_llm_service
from services.midi_management import midi_management_service

logger = logging.getLogger(__name__)


class SheetMusicController:
    """Controller for sheet music generation operations"""
    
    def __init__(self):
        """Initialize the controller"""
        self.llm_service = None  # Will be initialized lazily
        logger.info("SheetMusicController initialized")
    
    def generate_sheet_music(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate sheet music based on request parameters
        
        Args:
            request_data: Dictionary containing generation parameters
            
        Returns:
            Dict containing generated sheet music or error information
        """
        
        try:
            # Extract and validate parameters
            params = self._extract_parameters(request_data)
            
            # Validate parameters
            validation_result = self._get_llm_service().validate_parameters(
                instruments=params['instruments'],
                mood=params['mood'],
                style=params['style'],
                key=params['key'],
                time_signature=params['time_signature'],
                complexity=params['complexity'],
                duration_bars=params['duration_bars']
            )
            
            if not validation_result['valid']:
                return {
                    'success': False,
                    'error': {
                        'code': 'VALIDATION_ERROR',
                        'message': 'Invalid parameters provided',
                        'details': validation_result['errors']
                    }
                }
            
            # Log warnings if any
            if validation_result['warnings']:
                logger.warning(f"Parameter warnings: {validation_result['warnings']}")
            
            # Generate sheet music
            sheet_music_data = self._get_llm_service().generate_sheet_music(
                instruments=params['instruments'],
                mood=params['mood'],
                style=params['style'],
                key=params['key'],
                time_signature=params['time_signature'],
                tempo=params['tempo'],
                complexity=params['complexity'],
                duration_bars=params['duration_bars'],
                additional_instructions=params['additional_instructions']
            )
            
            # Add generation metadata
            sheet_music_data['generation_info'] = {
                'request_id': self._generate_request_id(),
                'generated_at': datetime.utcnow().isoformat(),
                'parameters_used': params,
                'validation_warnings': validation_result['warnings']
            }
            
            # Persist LLM JSON and render MIDI files
            persisted = self._persist_sheet_and_generate_midi(sheet_music_data)
            if persisted.get('json_path'):
                sheet_music_data['json_path'] = persisted['json_path']
            if persisted.get('midi_files'):
                sheet_music_data['midi_files'] = persisted['midi_files']

            logger.info(f"Sheet music generated successfully for {len(params['instruments'])} instruments")
            
            return {
                'success': True,
                'data': sheet_music_data,
                'message': 'Sheet music generated successfully'
            }
            
        except Exception as e:
            logger.error(f"Error in sheet music generation: {e}")
            return {
                'success': False,
                'error': {
                    'code': 'GENERATION_ERROR',
                    'message': 'Failed to generate sheet music',
                    'details': str(e)
                }
            }
    
    def _extract_parameters(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract and normalize parameters from request data"""
        
        # Required parameters
        instruments = request_data.get('instruments', [])
        if not instruments:
            raise ValueError("Instruments list is required")
        
        # Optional parameters with defaults
        params = {
            'instruments': instruments,
            'mood': request_data.get('mood', 'happy'),
            'style': request_data.get('style', 'jazz'),
            'key': request_data.get('key', 'C'),
            'time_signature': request_data.get('time_signature', '4/4'),
            'tempo': request_data.get('tempo'),
            'complexity': request_data.get('complexity', 'intermediate'),
            'duration_bars': request_data.get('duration_bars', 16),
            'additional_instructions': request_data.get('additional_instructions')
        }
        
        # Normalize string parameters
        params['mood'] = str(params['mood']).lower().strip()
        params['style'] = str(params['style']).lower().strip()
        params['key'] = str(params['key']).strip()
        params['time_signature'] = str(params['time_signature']).strip()
        params['complexity'] = str(params['complexity']).lower().strip()
        
        # Validate instruments list
        if not isinstance(instruments, list):
            raise ValueError("Instruments must be a list")
        
        if len(instruments) == 0:
            raise ValueError("At least one instrument is required")
        
        if len(instruments) > 10:
            raise ValueError("Maximum 10 instruments allowed")
        
        # Normalize instrument names
        params['instruments'] = [str(instrument).lower().strip() for instrument in instruments]
        
        # Validate duration
        if not isinstance(params['duration_bars'], int) or params['duration_bars'] < 1:
            raise ValueError("Duration must be a positive integer")
        
        # Validate tempo if provided
        if params['tempo'] is not None:
            if not isinstance(params['tempo'], int) or params['tempo'] < 40 or params['tempo'] > 200:
                raise ValueError("Tempo must be an integer between 40 and 200 BPM")
        
        return params
    
    def _get_llm_service(self):
        """Get the LLM service instance (lazy initialization)"""
        if self.llm_service is None:
            self.llm_service = get_llm_service()
        return self.llm_service
    
    def _generate_request_id(self) -> str:
        """Generate a unique request ID"""
        import uuid
        return str(uuid.uuid4())[:8]
    
    def get_available_options(self) -> Dict[str, Any]:
        """Get available options for sheet music generation"""
        
        return {
            'instruments': [
                {'id': 'piano', 'name': 'Piano', 'category': 'keyboard'},
                {'id': 'guitar', 'name': 'Guitar', 'category': 'strings'},
                {'id': 'electric_guitar', 'name': 'Electric Guitar', 'category': 'strings'},
                {'id': 'acoustic_guitar', 'name': 'Acoustic Guitar', 'category': 'strings'},
                {'id': 'bass', 'name': 'Bass', 'category': 'strings'},
                {'id': 'electric_bass', 'name': 'Electric Bass', 'category': 'strings'},
                {'id': 'drums', 'name': 'Drums', 'category': 'percussion'},
                {'id': 'saxophone', 'name': 'Saxophone', 'category': 'woodwind'},
                {'id': 'trumpet', 'name': 'Trumpet', 'category': 'brass'},
                {'id': 'trombone', 'name': 'Trombone', 'category': 'brass'},
                {'id': 'violin', 'name': 'Violin', 'category': 'strings'},
                {'id': 'cello', 'name': 'Cello', 'category': 'strings'},
                {'id': 'flute', 'name': 'Flute', 'category': 'woodwind'},
                {'id': 'clarinet', 'name': 'Clarinet', 'category': 'woodwind'},
                {'id': 'keyboard', 'name': 'Keyboard', 'category': 'keyboard'},
                {'id': 'vocal', 'name': 'Vocal', 'category': 'voice'}
            ],
            'moods': [
                {'id': 'happy', 'name': 'Happy', 'description': 'Upbeat and cheerful'},
                {'id': 'sad', 'name': 'Sad', 'description': 'Melancholic and emotional'},
                {'id': 'energetic', 'name': 'Energetic', 'description': 'High energy and dynamic'},
                {'id': 'calm', 'name': 'Calm', 'description': 'Peaceful and relaxed'},
                {'id': 'dramatic', 'name': 'Dramatic', 'description': 'Intense and powerful'},
                {'id': 'playful', 'name': 'Playful', 'description': 'Fun and lighthearted'},
                {'id': 'melancholic', 'name': 'Melancholic', 'description': 'Thoughtful and introspective'},
                {'id': 'upbeat', 'name': 'Upbeat', 'description': 'Positive and lively'}
            ],
            'styles': [
                {'id': 'jazz', 'name': 'Jazz', 'description': 'Improvisational and swing-based'},
                {'id': 'rock', 'name': 'Rock', 'description': 'Electric guitars and driving rhythms'},
                {'id': 'classical', 'name': 'Classical', 'description': 'Traditional orchestral music'},
                {'id': 'blues', 'name': 'Blues', 'description': '12-bar progression and soulful melodies'},
                {'id': 'funk', 'name': 'Funk', 'description': 'Syncopated rhythms and bass lines'},
                {'id': 'latin', 'name': 'Latin', 'description': 'Salsa, bossa nova, and Latin rhythms'},
                {'id': 'pop', 'name': 'Pop', 'description': 'Catchy melodies and modern production'},
                {'id': 'ballad', 'name': 'Ballad', 'description': 'Slow, emotional songs'},
                {'id': 'folk', 'name': 'Folk', 'description': 'Acoustic and storytelling'},
                {'id': 'electronic', 'name': 'Electronic', 'description': 'Synthesized sounds and beats'}
            ],
            'keys': [
                {'id': 'C', 'name': 'C Major', 'sharps_flats': 'No sharps or flats'},
                {'id': 'G', 'name': 'G Major', 'sharps_flats': '1 sharp (F#)'},
                {'id': 'D', 'name': 'D Major', 'sharps_flats': '2 sharps (F#, C#)'},
                {'id': 'A', 'name': 'A Major', 'sharps_flats': '3 sharps (F#, C#, G#)'},
                {'id': 'E', 'name': 'E Major', 'sharps_flats': '4 sharps (F#, C#, G#, D#)'},
                {'id': 'B', 'name': 'B Major', 'sharps_flats': '5 sharps (F#, C#, G#, D#, A#)'},
                {'id': 'F#', 'name': 'F# Major', 'sharps_flats': '6 sharps'},
                {'id': 'F', 'name': 'F Major', 'sharps_flats': '1 flat (Bb)'},
                {'id': 'Bb', 'name': 'Bb Major', 'sharps_flats': '2 flats (Bb, Eb)'},
                {'id': 'Eb', 'name': 'Eb Major', 'sharps_flats': '3 flats (Bb, Eb, Ab)'},
                {'id': 'Ab', 'name': 'Ab Major', 'sharps_flats': '4 flats (Bb, Eb, Ab, Db)'},
                {'id': 'Db', 'name': 'Db Major', 'sharps_flats': '5 flats'},
                {'id': 'Gb', 'name': 'Gb Major', 'sharps_flats': '6 flats'}
            ],
            'time_signatures': [
                {'id': '4/4', 'name': '4/4 (Common Time)', 'description': 'Four beats per measure'},
                {'id': '3/4', 'name': '3/4 (Waltz)', 'description': 'Three beats per measure'},
                {'id': '2/4', 'name': '2/4', 'description': 'Two beats per measure'},
                {'id': '6/8', 'name': '6/8', 'description': 'Compound duple time'},
                {'id': '5/4', 'name': '5/4', 'description': 'Five beats per measure'},
                {'id': '7/8', 'name': '7/8', 'description': 'Seven beats per measure'},
                {'id': '9/8', 'name': '9/8', 'description': 'Compound triple time'}
            ],
            'complexity_levels': [
                {'id': 'beginner', 'name': 'Beginner', 'description': 'Simple melodies and basic chords'},
                {'id': 'intermediate', 'name': 'Intermediate', 'description': 'Moderate difficulty with some technique'},
                {'id': 'advanced', 'name': 'Advanced', 'description': 'Complex harmonies and advanced techniques'}
            ],
            'defaults': {
                'mood': 'happy',
                'style': 'jazz',
                'key': 'C',
                'time_signature': '4/4',
                'complexity': 'intermediate',
                'duration_bars': 16
            }
        }

    def _persist_sheet_and_generate_midi(self, sheet_music_json: Dict[str, Any]) -> Dict[str, Any]:
        """Save LLM JSON to disk and generate per-instrument MIDI files.

        Returns a dict with keys: json_path, midi_files (dict)
        """
        output_root = 'generated_sheets'
        json_dir = os.path.join(output_root, 'json')
        os.makedirs(json_dir, exist_ok=True)

        title = sheet_music_json.get('title') or sheet_music_json.get('composition_title') or 'Composition'
        req_id = (sheet_music_json.get('generation_info') or {}).get('request_id') or self._generate_request_id()

        safe_title = ''.join(c if c.isalnum() or c in ('-', '_') else '_' for c in title)
        json_filename = f"{safe_title}_{req_id}.json"
        json_path = os.path.join(json_dir, json_filename)

        try:
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(sheet_music_json, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to write LLM JSON to {json_path}: {e}")
            json_path = ''

        # Generate MIDI files
        try:
            midi_files = midi_management_service.generate_per_instrument_midis(sheet_music_json)
        except Exception as e:
            logger.error(f"Failed to generate MIDI files: {e}")
            midi_files = {}

        return {
            'json_path': json_path,
            'midi_files': midi_files
        }


# Global instance
sheet_music_controller = SheetMusicController()
