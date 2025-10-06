"""
Quick test for MIDI management service.
Run: python test_midi_management.py
"""

from services.midi_management import midi_management_service
import json

sample_llm_output = {
    "title": "Jazz Breeze",
    "tempo": 120,
    "key": "C",
    "time_signature": "4/4",
    "duration_bars": 8,
    "instruments": {
        "piano": {
            "notes": "C4, E4, G4, C5",
            "rhythm": "Quarter notes",
            "dynamics": "mf",
            "difficulty": "beginner"
        },
        "guitar": {
            "notes": "C4, E4, G4, C5",
            "rhythm": "Quarter notes",
            "dynamics": "mf",
            "difficulty": "beginner"
        }
    }
}

def main():
    results = midi_management_service.generate_per_instrument_midis(sample_llm_output)
    print("MIDI files generated:")
    print(json.dumps(results, indent=2))

if __name__ == "__main__":
    main()


