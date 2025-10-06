"""
LLM Service for Sheet Music Generation
Handles OpenAI integration and prompt engineering for music generation
"""

import os
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import openai
from openai import OpenAI

logger = logging.getLogger(__name__)


class SheetMusicLLMService:
    """Service for generating sheet music using OpenAI's GPT models"""
    
    def __init__(self):
        """Initialize the OpenAI client"""
        self.api_key = os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            logger.warning("OPENAI_API_KEY not configured - will use fallback responses")
            self.client = None
        else:
            try:
                self.client = OpenAI(api_key=self.api_key)
                logger.info("OpenAI client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI client: {e}")
                self.client = None
        
        self.model = os.getenv('OPENAI_MODEL', 'gpt-4')  # Default to GPT-4 for better quality
        self.max_tokens = int(os.getenv('OPENAI_MAX_TOKENS', '2000'))
        self.temperature = float(os.getenv('OPENAI_TEMPERATURE', '0.7'))
        
        logger.info(f"Initialized LLM service with model: {self.model}")
    
    def generate_sheet_music(self, 
                           instruments: List[str],
                           mood: str = "happy",
                           style: str = "jazz",
                           key: str = "C",
                           time_signature: str = "4/4",
                           tempo: Optional[int] = None,
                           complexity: str = "intermediate",
                           duration_bars: int = 16,
                           additional_instructions: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate sheet music using OpenAI
        
        Args:
            instruments: List of instruments to generate parts for
            mood: Musical mood (happy, sad, energetic, calm, etc.)
            style: Musical style/genre (jazz, rock, classical, etc.)
            key: Musical key (C, G, D, etc.)
            time_signature: Time signature (4/4, 3/4, etc.)
            tempo: Tempo in BPM (if None, LLM will decide)
            complexity: Difficulty level (beginner, intermediate, advanced)
            duration_bars: Number of bars to generate
            additional_instructions: Any additional musical instructions
            
        Returns:
            Dict containing generated sheet music data
        """
        
        # Check if OpenAI client is available
        if not self.client:
            logger.warning("OpenAI client not available, using fallback response")
            return self._create_fallback_response(instruments, style, key, time_signature)
        
        try:
            # Build the dynamic prompt
            prompt = self._build_prompt(
                instruments=instruments,
                mood=mood,
                style=style,
                key=key,
                time_signature=time_signature,
                tempo=tempo,
                complexity=complexity,
                duration_bars=duration_bars,
                additional_instructions=additional_instructions
            )
            
            logger.info(f"Generating sheet music for {len(instruments)} instruments in {style} style")
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a professional music composer and arranger. Generate detailed sheet music instructions in JSON format. Always respond with valid JSON only, no additional text."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            # Parse the response
            generated_content = response.choices[0].message.content
            
            # Try to extract JSON from the response (in case there's extra text)
            try:
                # First try direct parsing
                sheet_music_data = json.loads(generated_content)
            except json.JSONDecodeError:
                # If that fails, try to find JSON within the response
                import re
                json_match = re.search(r'\{.*\}', generated_content, re.DOTALL)
                if json_match:
                    sheet_music_data = json.loads(json_match.group())
                else:
                    raise json.JSONDecodeError("No valid JSON found in response", generated_content, 0)
            
            # Add metadata
            sheet_music_data['metadata'] = {
                'generated_at': datetime.utcnow().isoformat(),
                'model_used': self.model,
                'instruments': instruments,
                'parameters': {
                    'mood': mood,
                    'style': style,
                    'key': key,
                    'time_signature': time_signature,
                    'tempo': sheet_music_data.get('tempo'),
                    'complexity': complexity,
                    'duration_bars': duration_bars
                }
            }
            
            logger.info("Sheet music generated successfully")
            return sheet_music_data
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            return self._create_fallback_response(instruments, style, key, time_signature)
            
        except Exception as e:
            logger.error(f"Error generating sheet music: {e}")
            return self._create_fallback_response(instruments, style, key, time_signature)
    
    def _build_prompt(self, 
                     instruments: List[str],
                     mood: str,
                     style: str,
                     key: str,
                     time_signature: str,
                     tempo: Optional[int],
                     complexity: str,
                     duration_bars: int,
                     additional_instructions: Optional[str]) -> str:
        """Build the dynamic prompt for music generation"""
        
        prompt = f"""Generate sheet music for a collaborative music session with the following specifications:

MUSICAL PARAMETERS:
- Key: {key}
- Time Signature: {time_signature}
- Style/Genre: {style}
- Mood: {mood}
- Complexity Level: {complexity}
- Duration: {duration_bars} bars
- Instruments: {', '.join(instruments)}"""

        if tempo:
            prompt += f"\n- Tempo: {tempo} BPM"
        else:
            prompt += "\n- Tempo: Choose appropriate tempo for the style"

        if additional_instructions:
            prompt += f"\n- Additional Instructions: {additional_instructions}"

        prompt += f"""

REQUIREMENTS:
1. Create a {style}-style composition that captures a {mood} mood
2. Generate specific parts for each instrument: {', '.join(instruments)}
3. Ensure parts are appropriate for {complexity} level players
4. Include chord progressions and harmonic structure
5. Make it {duration_bars} bars long
6. Consider the musical style's typical characteristics

OUTPUT FORMAT (JSON):
{{
    "title": "Generated composition title",
    "tempo": 120,
    "key": "{key}",
    "time_signature": "{time_signature}",
    "style": "{style}",
    "mood": "{mood}",
    "structure": [
        "Intro (4 bars)",
        "Verse (8 bars)", 
        "Chorus (4 bars)"
    ],
    "instruments": {{
        "instrument_name": {{
            "notes": "Specific notes and melody",
            "rhythm": "Rhythmic pattern",
            "chords": "Chord symbols if applicable",
            "dynamics": "Volume markings",
            "technique": "Playing techniques",
            "difficulty": "{complexity}"
        }}
    }},
    "chord_progression": "I-V-vi-IV or similar",
    "musical_notes": "Brief description of the composition's character"
}}

Generate creative, playable sheet music that musicians can perform together."""

        return prompt
    
    def _create_fallback_response(self, 
                                 instruments: List[str],
                                 style: str,
                                 key: str,
                                 time_signature: str) -> Dict[str, Any]:
        """Create a fallback response when LLM fails"""
        
        logger.warning("Using fallback response due to LLM failure")
        
        # Simple fallback patterns based on style
        fallback_patterns = {
            "jazz": {
                "tempo": 120,
                "chord_progression": "ii-V-I",
                "structure": ["Intro (4 bars)", "A Section (8 bars)", "B Section (8 bars)"]
            },
            "rock": {
                "tempo": 140,
                "chord_progression": "I-V-vi-IV",
                "structure": ["Intro (4 bars)", "Verse (8 bars)", "Chorus (4 bars)"]
            },
            "classical": {
                "tempo": 100,
                "chord_progression": "I-vi-IV-V",
                "structure": ["Theme (8 bars)", "Variation (8 bars)"]
            },
            "blues": {
                "tempo": 110,
                "chord_progression": "I-I-I-I-IV-IV-I-I-V-IV-I-I",
                "structure": ["12-bar blues progression"]
            }
        }
        
        pattern = fallback_patterns.get(style, fallback_patterns["jazz"])
        
        # Generate simple parts for each instrument
        instrument_parts = {}
        for instrument in instruments:
            instrument_parts[instrument] = {
                "notes": f"Simple melody in {key}",
                "rhythm": "Quarter notes",
                "chords": pattern["chord_progression"],
                "dynamics": "mf",
                "technique": "Standard playing",
                "difficulty": "beginner"
            }
        
        return {
            "title": f"Fallback {style.title()} Piece",
            "tempo": pattern["tempo"],
            "key": key,
            "time_signature": time_signature,
            "style": style,
            "mood": "neutral",
            "structure": pattern["structure"],
            "instruments": instrument_parts,
            "chord_progression": pattern["chord_progression"],
            "musical_notes": f"Simple {style} composition generated as fallback",
            "metadata": {
                "generated_at": datetime.utcnow().isoformat(),
                "model_used": "fallback",
                "instruments": instruments,
                "fallback": True
            }
        }
    
    def validate_parameters(self, 
                           instruments: List[str],
                           mood: str,
                           style: str,
                           key: str,
                           time_signature: str,
                           complexity: str,
                           duration_bars: int) -> Dict[str, Any]:
        """Validate input parameters and return validation results"""
        
        errors = []
        warnings = []
        
        # Valid instruments
        valid_instruments = [
            "piano", "guitar", "bass", "drums", "saxophone", "trumpet",
            "violin", "cello", "flute", "clarinet", "trombone", "keyboard",
            "electric_guitar", "acoustic_guitar", "electric_bass", "vocal"
        ]
        
        for instrument in instruments:
            if instrument.lower() not in valid_instruments:
                warnings.append(f"Unknown instrument: {instrument}")
        
        # Valid keys
        valid_keys = ["C", "G", "D", "A", "E", "B", "F#", "C#", "F", "Bb", "Eb", "Ab", "Db", "Gb"]
        if key not in valid_keys:
            errors.append(f"Invalid key: {key}. Must be one of {valid_keys}")
        
        # Valid time signatures
        valid_time_signatures = ["4/4", "3/4", "2/4", "6/8", "5/4", "7/8", "9/8"]
        if time_signature not in valid_time_signatures:
            errors.append(f"Invalid time signature: {time_signature}")
        
        # Valid complexity levels
        valid_complexity = ["beginner", "intermediate", "advanced"]
        if complexity not in valid_complexity:
            errors.append(f"Invalid complexity: {complexity}")
        
        # Valid moods
        valid_moods = ["happy", "sad", "energetic", "calm", "dramatic", "playful", "melancholic", "upbeat"]
        if mood.lower() not in valid_moods:
            warnings.append(f"Unusual mood: {mood}")
        
        # Duration validation
        if duration_bars < 4:
            errors.append("Duration must be at least 4 bars")
        elif duration_bars > 64:
            warnings.append("Very long duration may result in complex compositions")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }


# Global instance - will be initialized lazily
llm_service = None

def get_llm_service():
    """Get or create the LLM service instance"""
    global llm_service
    if llm_service is None:
        llm_service = SheetMusicLLMService()
    return llm_service
