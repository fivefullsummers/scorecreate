# ScoreCreate - Technical Architecture & Implementation Plan

## System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend (UI)                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Composer   │  │Instrumentalist│  │   Listener   │          │
│  │  Interface   │  │  Interface    │  │  Interface   │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└────────────────────┬────────────────────────────────────────────┘
                     │ REST API (JSON)
                     │
┌────────────────────┴────────────────────────────────────────────┐
│                      Flask Backend API                           │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                    API Routes Layer                      │   │
│  │  • Session Management  • Instrumentalist  • Listener     │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                  Business Logic Layer                    │   │
│  │  • Session State Manager  • Weighted Average Calculator  │   │
│  │  • Timer Manager          • Validation                   │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                 Integration Layer                        │   │
│  │  • OpenAI/ChatGPT Client  • Sheet Music Generator        │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                   Data Storage Layer                     │   │
│  │  • In-Memory Store (Dict) or Redis                       │   │
│  └──────────────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     │ API Calls
                     │
┌────────────────────┴────────────────────────────────────────────┐
│                    External Services                             │
│  • OpenAI GPT-4 API (Music Generation & Composition)            │
│  • (Optional) Music Notation Libraries                          │
└──────────────────────────────────────────────────────────────────┘
```

---

## Technology Stack

### Backend
- **Framework**: Flask 3.x
- **API**: RESTful with JSON responses
- **CORS**: Flask-CORS
- **Session Storage**: Python dict (MVP) → Redis (production)
- **LLM Integration**: OpenAI Python SDK
- **Environment**: Python 3.9+
- **Music Notation**: MusicXML, ABC notation, or custom format

### Frontend (Recommendations)
- **Framework**: React, Vue, or vanilla JS
- **HTTP Client**: Axios or Fetch API
- **Music Rendering**: OpenSheetMusicDisplay, VexFlow, or abcjs
- **State Management**: Context API, Redux, or Vuex
- **Styling**: Tailwind CSS or Material-UI

### Development Tools
- **API Testing**: Postman, Insomnia, or curl
- **Environment**: python-venv or conda
- **Version Control**: Git
- **Package Management**: pip with requirements.txt

---

## Project Structure

```
scorecreate/
├── app.py                          # Main Flask application entry point
├── requirements.txt                # Python dependencies
├── .env                            # Environment variables (not in git)
├── .gitignore                      # Git ignore file
├── README.md                       # Setup and usage instructions
├── PROJECT_CHECKLIST.md            # Implementation tracking
├── API_DOCUMENTATION.md            # API reference for UI developers
├── ARCHITECTURE.md                 # This file
│
├── config/
│   └── config.py                   # Configuration settings
│
├── models/
│   ├── __init__.py
│   ├── session.py                  # Session data model
│   ├── instrumentalist.py          # Instrumentalist data model
│   └── listener.py                 # Listener data model
│
├── routes/
│   ├── __init__.py
│   ├── session_routes.py           # Session management endpoints
│   ├── instrumentalist_routes.py   # Instrumentalist endpoints
│   ├── listener_routes.py          # Listener endpoints
│   └── sheet_music_routes.py       # Sheet music generation endpoints ✅
│
├── services/
│   ├── __init__.py
│   ├── session_manager.py          # Session CRUD and state management
│   ├── music_processor.py          # Weighted average calculations
│   ├── llm_service.py              # OpenAI integration for sheet music generation ✅
│   ├── sheet_music_controller.py   # Sheet music generation controller ✅
│   ├── sheet_music_generator.py    # Sheet music creation
│   └── timer_service.py            # Countdown and deadline management
│
├── utils/
│   ├── __init__.py
│   ├── validators.py               # Input validation
│   ├── id_generator.py             # Unique ID generation
│   └── constants.py                # Constants (instruments, keys, etc.)
│
├── storage/
│   ├── __init__.py
│   └── session_store.py            # In-memory or Redis store
│
├── templates/                      # Optional: Basic HTML templates
│   └── index.html
│
└── tests/
    ├── __init__.py
    ├── test_session_routes.py
    ├── test_music_processor.py
    └── test_llm_service.py
```

---

## Data Models

### Session Model
```python
{
    "session_id": "ABC123XYZ",           # 9-char alphanumeric
    "composer_name": "John Doe",
    "session_name": "Jazz Jam",
    "status": "collecting",               # waiting|collecting|processing|completed|expired
    "created_at": datetime,
    "submission_deadline": datetime,      # None until started
    "submission_timeout": 300,            # seconds
    "available_instruments": [...],
    "instrumentalists": {...},            # Dict keyed by instrumentalist_id
    "listeners": {...},                   # Dict keyed by listener_id
    "aggregated_choices": {               # Set after collection
        "key": "G",
        "time_signature": "4/4",
        "tempo": 120,                     # Set by LLM
        "style": "jazz"
    },
    "sheet_music": {...}                  # Dict keyed by instrumentalist_id
}
```

### Instrumentalist Model
```python
{
    "id": "inst_001",
    "name": "Alice",
    "instrument": "piano",                # None until selected
    "joined_at": datetime,
    "sheet_music_url": None               # Set after generation
}
```

### Listener Model
```python
{
    "id": "list_001",
    "name": "Bob",
    "submitted": False,
    "joined_at": datetime,
    "submitted_at": None,
    "choices": {
        "key": "G",
        "time_signature": "4/4",
        "style": "jazz"
    }
}
```

---

## Implementation Phases

### Phase 1: Core Setup (2-3 hours)
**Goal**: Basic Flask app with session creation

**Tasks**:
1. Create project structure
2. Set up Flask app with CORS
3. Create requirements.txt
4. Implement session creation endpoint
5. Implement basic in-memory storage
6. Test with Postman/curl

**Deliverable**: Can create a session and get session details

---

### Phase 2: Participant Management (2-3 hours)
**Goal**: Allow instrumentalists and listeners to join

**Tasks**:
1. Implement instrumentalist join endpoint
2. Implement listener join endpoint
3. Implement instrument selection
4. Implement musical options endpoint
5. Add validation for all inputs
6. Test join and selection flows

**Deliverable**: Multiple users can join and make selections

---

### Phase 3: Submission & Timer Logic (2-3 hours)
**Goal**: Handle listener submissions with time limits

**Tasks**:
1. Implement submission endpoint
2. Create timer/deadline logic
3. Implement status checking endpoint
4. Add session state transitions
5. Handle submission deadline enforcement
6. Test timer expiry scenarios

**Deliverable**: Submissions work with time limits

---

### Phase 4: Weighted Average (1-2 hours)
**Goal**: Calculate collective decisions

**Tasks**:
1. Implement key averaging algorithm
2. Implement time signature averaging
3. Implement style averaging
4. Handle edge cases (no submissions, ties)
5. Unit test all averaging functions

**Deliverable**: Correct aggregated choices from listener data

---

### Phase 5: LLM Integration (3-4 hours) ✅ COMPLETED
**Goal**: Generate musical content with ChatGPT

**Tasks**:
1. ✅ Set up OpenAI client with error handling
2. ✅ Design dynamic prompt for music generation
3. ✅ Implement LLM call function with fallback
4. ✅ Parse LLM response for tempo and instructions
5. ✅ Add error handling and retries
6. ✅ Test with various musical parameters

**Deliverable**: LLM generates musical instructions with fallback support

---

### Phase 5.5: Sheet Music Generation API (2-3 hours) ✅ COMPLETED
**Goal**: Create standalone sheet music generation API

**Tasks**:
1. ✅ Create LLM service with dynamic prompts
2. ✅ Build controller for parameter validation
3. ✅ Implement REST endpoints for generation
4. ✅ Add options and validation endpoints
5. ✅ Test all endpoints thoroughly
6. ✅ Update documentation

**Deliverable**: Complete sheet music generation API ready for frontend integration

---

### Phase 6: Sheet Music Generation (4-5 hours)
**Goal**: Create displayable sheet music

**Tasks**:
1. Research sheet music formats (MusicXML vs ABC vs custom)
2. Implement generator for chosen format
3. Personalize for each instrument
4. Create retrieval endpoint
5. Add SVG/PDF rendering option
6. Test rendering in browser

**Deliverable**: Each instrumentalist gets personalized sheet music

---

### Phase 7: Polish & Error Handling (2-3 hours)
**Goal**: Production-ready backend

**Tasks**:
1. Standardize error responses
2. Add comprehensive validation
3. Implement session cleanup/expiry
4. Add logging
5. Write integration tests
6. Update documentation

**Deliverable**: Robust, tested API

---

## API Design Principles

### RESTful Conventions
- Use HTTP methods correctly (GET, POST, PUT, DELETE)
- Return appropriate status codes
- Use plural nouns for resources
- Version API if needed (/api/v1/)

### Response Format
**Success Response:**
```json
{
  "data": {...},
  "message": "Success message"
}
```

**Error Response:**
```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable message",
    "status": 400
  }
}
```

### Status Codes
- 200: Success
- 201: Created
- 400: Bad Request (validation errors)
- 403: Forbidden (deadline passed)
- 404: Not Found
- 410: Gone (session expired)
- 422: Unprocessable Entity
- 500: Internal Server Error

---

## Sheet Music Generation System ✅ IMPLEMENTED

### Architecture Overview
The sheet music generation system consists of three main components:

1. **LLM Service** (`services/llm_service.py`)
   - Handles OpenAI API integration
   - Builds dynamic prompts based on user parameters
   - Provides fallback responses when AI is unavailable
   - Validates input parameters

2. **Controller** (`services/sheet_music_controller.py`)
   - Business logic for sheet music generation
   - Parameter extraction and normalization
   - Request validation and error handling
   - Available options management

3. **Routes** (`routes/sheet_music_routes.py`)
   - REST API endpoints for sheet music generation
   - Input validation and error responses
   - Health checks and service status

### API Endpoints
- `POST /api/sheet-music/generate` - Generate sheet music
- `GET /api/sheet-music/options` - Get available options
- `POST /api/sheet-music/validate` - Validate parameters
- `GET /api/sheet-music/health` - Service health check

### Dynamic Prompt System
The system builds prompts dynamically based on user input:

```python
def _build_prompt(self, instruments, mood, style, key, time_signature, 
                 tempo, complexity, duration_bars, additional_instructions):
    # Builds comprehensive prompt with all parameters
    # Includes style-specific requirements
    # Requests JSON output format
```

### Fallback Strategy
When OpenAI is unavailable or fails:
1. Uses pre-defined patterns for common styles
2. Generates simple chord progressions
3. Provides basic rhythm patterns
4. Maintains API compatibility

### Error Handling
- Graceful degradation when AI is unavailable
- Comprehensive input validation
- Detailed error messages for debugging
- Fallback responses maintain functionality

---

## LLM Integration Strategy

### Prompt Design
```
You are a music composition assistant. Generate sheet music instructions for a collaborative music session.

Musical Parameters:
- Key: {key}
- Time Signature: {time_signature}
- Style: {style}
- Instruments: {instrument_list}

Generate a short, {style}-style composition suitable for {num_instrumentalists} players.
Provide:
1. Appropriate tempo (BPM) for this style
2. Chord progression (if applicable)
3. Specific part for each instrument with notes and rhythm
4. Overall structure (intro, verse, chorus, etc.)

Output format: JSON with tempo, structure, and per-instrument parts.
```

### Expected LLM Response Format
```json
{
  "tempo": 120,
  "style_notes": "Upbeat jazz with swing feel",
  "structure": ["Intro (4 bars)", "A Section (8 bars)", "B Section (8 bars)", "Outro (4 bars)"],
  "instruments": {
    "piano": {
      "notes": "C-E-G-C pattern, comping chords in rhythm...",
      "rhythm": "Quarter notes with syncopation...",
      "difficulty": "intermediate"
    },
    "guitar": {
      "notes": "Single-note melody line starting on G...",
      "rhythm": "Swing eighths...",
      "difficulty": "beginner"
    }
  }
}
```

### Fallback Strategy
If LLM fails:
1. Use pre-defined templates for common styles
2. Simple chord progressions (I-IV-V-I)
3. Default tempo based on style
4. Basic rhythm patterns

---

## Weighted Averaging Algorithms

### Key Selection
```python
def calculate_weighted_key(listener_choices):
    """
    Mode-based selection: Most selected key wins
    Tie-breaker: First submitted or random
    """
    key_counts = Counter([choice['key'] for choice in listener_choices])
    most_common = key_counts.most_common(1)
    return most_common[0][0] if most_common else "C"  # Default to C
```

### Time Signature Selection
```python
def calculate_weighted_time_signature(listener_choices):
    """
    Mode-based selection with default preference to 4/4
    """
    sig_counts = Counter([choice['time_signature'] for choice in listener_choices])
    most_common = sig_counts.most_common(1)
    return most_common[0][0] if most_common else "4/4"
```

### Style Selection
```python
def calculate_weighted_style(listener_choices):
    """
    Mode-based selection: Most voted style
    """
    style_counts = Counter([choice['style'] for choice in listener_choices])
    most_common = style_counts.most_common(1)
    return most_common[0][0] if most_common else "jazz"
```

**Alternative**: True weighted average where each listener's vote = 1/n weight

---

## Session State Machine

```
[CREATE SESSION]
       ↓
   ┌─────────┐
   │ WAITING │ ← Composer creates session, participants join
   └─────────┘
       ↓ [START]
   ┌───────────┐
   │COLLECTING │ ← Timer starts, listeners submit choices
   └───────────┘
       ↓ [TIMEOUT or MANUAL TRIGGER]
   ┌────────────┐
   │ PROCESSING │ ← LLM generates sheet music
   └────────────┘
       ↓ [GENERATION COMPLETE]
   ┌───────────┐
   │ COMPLETED │ ← Sheet music available
   └───────────┘
       ↓ [EXPIRE]
   ┌─────────┐
   │ EXPIRED │ ← Session cleaned up
   └─────────┘
```

### State Transition Rules
- `waiting → collecting`: Composer starts session
- `collecting → processing`: Timer expires OR composer manually triggers
- `processing → completed`: Sheet music generation succeeds
- `processing → collecting`: Generation fails (retry)
- `any → expired`: Session timeout or deletion

---

## Security Considerations

### No Authentication
- Accept the risk (suitable for MVP/demo)
- Session IDs should be long and random (9+ characters)
- Implement rate limiting to prevent abuse

### Data Validation
- Validate all inputs against allowed values
- Sanitize user-provided names
- Limit string lengths
- Check session_id format

### Rate Limiting
- Limit session creation per IP (5 per hour)
- Limit join requests (10 per minute per session)
- Limit LLM calls to prevent API quota exhaustion

### Session Management
- Auto-expire sessions after 1 hour of inactivity
- Clean up completed sessions after 24 hours
- Limit max instrumentalists (10) and listeners (20)

---

## Scaling Considerations

### MVP (Current Plan)
- In-memory storage (Python dict)
- Single Flask instance
- Suitable for 1-10 concurrent sessions
- No persistence across restarts

### Production Improvements
1. **Redis**: Replace in-memory storage for multi-instance support
2. **PostgreSQL**: Store session history
3. **Celery**: Background task queue for LLM generation
4. **WebSocket**: Replace polling with real-time updates
5. **CDN**: Serve generated PDFs/SVGs
6. **Caching**: Cache instrument lists, options
7. **Load Balancer**: Multiple Flask instances
8. **Docker**: Containerize for easy deployment

---

## Testing Strategy

### Unit Tests
- Session creation logic
- Weighted average calculations
- Validation functions
- ID generation
- State transitions

### Integration Tests
- Full session lifecycle (create → join → submit → generate)
- Timer expiry scenarios
- Multiple concurrent sessions
- Error handling flows

### Manual Testing Checklist
- [ ] Create session and verify ID generation
- [ ] Multiple instrumentalists join and select instruments
- [ ] Multiple listeners join and submit choices
- [ ] Timer countdown works correctly
- [ ] Weighted average calculates properly
- [ ] LLM generates appropriate music
- [ ] Sheet music displays correctly
- [ ] Session expires after timeout
- [ ] Error messages are clear
- [ ] Works on mobile devices (UI)

---

## Deployment Guide

### Local Development
```bash
# Setup
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with OPENAI_API_KEY

# Run
python app.py
```

### Production Options

**Option 1: Heroku**
```bash
heroku create scorecreate-api
heroku config:set OPENAI_API_KEY=sk-...
git push heroku main
```

**Option 2: Docker**
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-b", "0.0.0.0:5000", "app:app"]
```

**Option 3: Traditional VPS**
- Use Gunicorn + Nginx
- Set up supervisor for process management
- Configure firewall and SSL

---

## Future Enhancements

### High Priority
- [ ] WebSocket for real-time updates
- [ ] Redis for persistent storage
- [ ] Session history and replay
- [ ] PDF export for sheet music
- [ ] MIDI playback preview

### Medium Priority
- [ ] User accounts and saved sessions
- [ ] Custom instrument definitions
- [ ] More musical parameters (dynamics, articulation)
- [ ] Multi-language support
- [ ] Mobile app (React Native)

### Low Priority
- [ ] Social sharing features
- [ ] Session recording/playback
- [ ] Analytics dashboard
- [ ] Payment/premium features
- [ ] AI-powered music analysis

---

## Key Dependencies

### requirements.txt (Initial)
```
Flask==3.0.0
Flask-CORS==4.0.0
openai==1.3.0
python-dotenv==1.0.0
requests==2.31.0
```

### Optional (Production)
```
gunicorn==21.2.0
redis==5.0.1
celery==5.3.4
flask-limiter==3.5.0
pytest==7.4.3
```

---

## Questions to Address Before Coding

1. **Sheet Music Format**: MusicXML, ABC notation, or custom JSON?
2. **Complexity Level**: How complex should generated music be?
3. **LLM Model**: GPT-4 (better quality) or GPT-3.5-turbo (cheaper)?
4. **Session Limits**: Max instrumentalists? Max listeners?
5. **Default Timer**: 5 minutes? 10 minutes?
6. **Persistence**: Keep sessions after completion? For how long?
7. **Anonymous vs Named**: Should participants provide names?
8. **Editing**: Can listeners change choices before submitting?

---

## Success Metrics

### MVP Success Criteria
- [ ] Can create a session
- [ ] Multiple users can join and participate
- [ ] Timer works correctly
- [ ] Weighted averaging produces correct results
- [ ] LLM generates musical content
- [ ] Sheet music displays in browser
- [ ] No major bugs in happy path

### Performance Targets
- Session creation: < 100ms
- Join endpoint: < 50ms
- LLM generation: < 30 seconds
- Sheet music retrieval: < 200ms
- Support 10 concurrent sessions

---

## Contact & Support

For questions during development, refer to:
- API_DOCUMENTATION.md for endpoint details
- PROJECT_CHECKLIST.md for implementation tracking
- This document for architectural decisions

---

**Last Updated**: October 3, 2025
**Version**: 1.0
**Status**: Planning Phase

