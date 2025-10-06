"""
MIDI Management Service
Converts LLM (sheet music JSON) output into per-instrument MIDI files using music21.

Expected minimal LLM JSON structure (example):
{
  "title": "...",
  "tempo": 120,
  "key": "C",
  "time_signature": "4/4",
  "duration_bars": 16,
  "instruments": {
    "piano": {
      "notes": "C, E, G, C, ...",           # comma-separated note names (with optional octave, e.g., C4)
      "rhythm": "Quarter notes",             # optional; defaults to quarter notes
      "dynamics": "mf",                      # optional
      "difficulty": "beginner"               # optional
    },
    "guitar": { ... }
  }
}
"""

from __future__ import annotations

import os
import re
import logging
from typing import Dict, Any, List, Tuple

from music21 import stream, tempo as m21tempo, meter, key as m21key, note as m21note, instrument as m21inst

logger = logging.getLogger(__name__)


INSTRUMENT_NAME_TO_M21 = {
    # Keyboard / Piano family
    'piano': m21inst.Piano,
    'keyboard': m21inst.ElectricPiano,
    # Guitars
    'guitar': m21inst.AcousticGuitar,
    'electric_guitar': m21inst.ElectricGuitar,
    'acoustic_guitar': m21inst.AcousticGuitar,
    # Bass
    'bass': m21inst.ElectricBass,
    'electric_bass': m21inst.ElectricBass,
    # Drums (mapped to Percussion; MIDI file will be pitched unless routed to channel 10 externally)
    'drums': m21inst.Woodblock,  # placeholder pitched percussion
    # Winds / Brass / Strings
    'saxophone': m21inst.AltoSaxophone,
    'trumpet': m21inst.Trumpet,
    'trombone': m21inst.Trombone,
    'violin': m21inst.Violin,
    'cello': m21inst.Violoncello,
    'flute': m21inst.Flute,
    'clarinet': m21inst.Clarinet,
    # Voice
    'vocal': m21inst.Vocalist
}


RHYTHM_DEFAULT_QUARTER = 1.0  # quarter-note duration in quarterLength units


def _parse_time_signature(sig: str) -> Tuple[int, int]:
    """Parse time signature like '4/4' -> (4,4). Defaults to (4,4) on failure."""
    try:
        num, den = sig.split('/')
        return int(num), int(den)
    except Exception:
        return 4, 4


def _normalize_note_token(tok: str) -> str:
    """Normalize a note token like ' C4 ' -> 'C4'. Accepts unicode flats/sharps.
    If octave missing, defaults to 4.
    """
    t = tok.strip()
    if not t:
        return ''
    # Replace unicode accidentals
    t = t.replace('♭', 'b').replace('♯', '#')
    # If no digit (octave) present, append default octave 4
    if not re.search(r"\d", t):
        t = f"{t}4"
    return t


def _duration_from_rhythm_text(rhythm_text: str | None) -> float:
    if not rhythm_text:
        return RHYTHM_DEFAULT_QUARTER
    text = rhythm_text.lower()
    if 'whole' in text:
        return 4.0
    if 'half' in text:
        return 2.0
    if 'eighth' in text:
        return 0.5
    if 'sixteenth' in text:
        return 0.25
    # default to quarter
    return RHYTHM_DEFAULT_QUARTER


def _instrument_part_name(inst_name: str) -> str:
    return inst_name.replace('_', ' ').title()


class MidiManagementService:
    """Converts LLM JSON output into per-instrument MIDI files using music21."""

    def __init__(self, output_dir: str = os.path.join('generated_sheets', 'midi')):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        logger.info(f"MIDI output directory: {self.output_dir}")

    def generate_per_instrument_midis(self, llm_json: Dict[str, Any]) -> Dict[str, str]:
        """
        Create a separate MIDI file for each instrument described in llm_json.

        Returns: dict of instrument_name -> midi_file_path
        """
        results: Dict[str, str] = {}

        title = llm_json.get('title') or llm_json.get('composition_title') or 'Composition'
        tempo_bpm = int(llm_json.get('tempo') or 120)
        key_str = llm_json.get('key') or 'C'
        time_sig = llm_json.get('time_signature') or '4/4'
        duration_bars = int(llm_json.get('duration_bars') or 8)

        num, den = _parse_time_signature(time_sig)

        instruments_data: Dict[str, Any] = llm_json.get('instruments') or {}
        if not instruments_data:
            logger.warning('No instruments found in LLM JSON. Nothing to render.')
            return results

        for inst_name, inst_info in instruments_data.items():
            try:
                part_stream = stream.Part()

                # Set instrument
                m21_inst_cls = INSTRUMENT_NAME_TO_M21.get(inst_name.lower(), m21inst.Piano)
                part_stream.insert(0, m21_inst_cls())
                part_stream.partName = _instrument_part_name(inst_name)

                # Set global context elements
                s = stream.Score(id=title)
                s.insert(0, m21tempo.MetronomeMark(number=tempo_bpm))
                s.insert(0, meter.TimeSignature(f"{num}/{den}"))
                try:
                    s.insert(0, m21key.Key(key_str))
                except Exception:
                    # fallback if mode not recognized
                    s.insert(0, m21key.Key('C'))

                # Build notes
                raw_notes = (inst_info or {}).get('notes') or ''
                rhythm_text = (inst_info or {}).get('rhythm')
                ql = _duration_from_rhythm_text(rhythm_text)

                note_tokens: List[str] = [t for t in [nt.strip() for nt in raw_notes.split(',')] if t]
                if not note_tokens:
                    # fallback simple tonic arpeggio by duration
                    base = key_str.replace('m', '')  # crude
                    note_tokens = [base, base+'E', base+'G', base]

                # Create measures to approximately fill duration_bars
                beats_per_bar = num * (4 / den)
                beats_total = int(duration_bars * beats_per_bar)
                if beats_total <= 0:
                    beats_total = int(8 * beats_per_bar)

                # Add notes, cycling tokens
                idx = 0
                beats_accum = 0.0
                while beats_accum < beats_total:
                    tok = _normalize_note_token(note_tokens[idx % len(note_tokens)])
                    idx += 1
                    try:
                        n = m21note.Note(tok)
                    except Exception:
                        # If parsing fails, default to C4
                        n = m21note.Note('C4')
                    n.quarterLength = ql
                    part_stream.append(n)
                    beats_accum += ql

                s.insert(0, part_stream)

                # Write MIDI for this instrument
                safe_title = re.sub(r"[^A-Za-z0-9_-]", "_", title)
                midi_filename = f"{safe_title}_{inst_name}.mid"
                midi_path = os.path.join(self.output_dir, midi_filename)
                s.write('midi', midi_path)
                results[inst_name] = midi_path
                logger.info(f"Wrote MIDI for {inst_name}: {midi_path}")

            except Exception as e:
                logger.error(f"Failed to render MIDI for {inst_name}: {e}")

        return results


# Global service instance
midi_management_service = MidiManagementService()


