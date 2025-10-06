# ScoreCreate - API Documentation for UI Integration

## Base URL
```
http://localhost:5000/api
```

---

## Table of Contents
1. [Session Management](#session-management)
2. [Instrumentalist Endpoints](#instrumentalist-endpoints)
3. [Listener Endpoints](#listener-endpoints)
4. [Sheet Music Generation](#sheet-music-generation)
5. [Data Models](#data-models)
6. [Error Handling](#error-handling)
7. [UI Flow Guide](#ui-flow-guide)

---

## Session Management

### Create Session
**Endpoint:** `POST /api/session/create`

**Description:** Composer creates a new music session

**Request Body:**
```json
{
  "composer_name": "John Doe",
  "session_name": "Jazz Jam Session",
  "submission_timeout": 300,
  "available_instruments": ["piano", "guitar", "bass", "drums", "saxophone", "trumpet"]
}
```

**Response:**
```json
{
  "session_id": "ABC123XYZ",
  "status": "waiting",
  "created_at": "2025-10-03T14:30:00Z",
  "submission_deadline": null,
  "message": "Session created successfully"
}
```

**UI Notes:**
- Display session_id prominently for sharing
- Store session_id in state for subsequent calls
- Show "waiting for participants" status

---

### Get Session Details
**Endpoint:** `GET /api/session/<session_id>`

**Description:** Retrieve complete session information

**Response:**
```json
{
  "session_id": "ABC123XYZ",
  "composer_name": "John Doe",
  "session_name": "Jazz Jam Session",
  "status": "collecting",
  "created_at": "2025-10-03T14:30:00Z",
  "submission_deadline": "2025-10-03T14:35:00Z",
  "submission_timeout": 300,
  "instrumentalists": [
    {
      "id": "inst_001",
      "name": "Alice",
      "instrument": "piano",
      "joined_at": "2025-10-03T14:31:00Z"
    }
  ],
  "listeners": [
    {
      "id": "list_001",
      "name": "Bob",
      "submitted": true,
      "joined_at": "2025-10-03T14:32:00Z"
    }
  ],
  "total_instrumentalists": 1,
  "total_listeners": 1,
  "listeners_submitted": 1
}
```

**UI Notes:**
- Poll this endpoint every 2-3 seconds for updates
- Display participant counts
- Show submission progress (X/Y listeners submitted)

---

### Get Session Status
**Endpoint:** `GET /api/session/<session_id>/status`

**Description:** Lightweight endpoint to check session state

**Response:**
```json
{
  "status": "collecting",
  "listeners_submitted": 3,
  "total_listeners": 5,
  "time_remaining": 245,
  "can_generate": false
}
```

**Possible Status Values:**
- `waiting` - Session created, waiting to start
- `collecting` - Accepting listener submissions
- `processing` - Generating sheet music
- `completed` - Sheet music ready
- `expired` - Session timeout/closed

**UI Notes:**
- Use for timer display
- Enable/disable submit buttons based on status
- Show countdown timer using time_remaining

---

### Start Collection Phase
**Endpoint:** `POST /api/session/<session_id>/start`

**Description:** Composer starts the submission timer

**Response:**
```json
{
  "status": "collecting",
  "submission_deadline": "2025-10-03T14:35:00Z",
  "message": "Collection phase started"
}
```

**UI Notes:**
- Only composer can trigger this
- Starts the countdown timer
- Locks session configuration

---

### Delete Session
**Endpoint:** `DELETE /api/session/<session_id>`

**Description:** Close and remove session

**Response:**
```json
{
  "message": "Session deleted successfully"
}
```

---

## Instrumentalist Endpoints

### Get Available Instruments
**Endpoint:** `GET /api/session/<session_id>/instruments`

**Description:** Retrieve list of instruments set by composer

**Response:**
```json
{
  "instruments": [
    {
      "id": "piano",
      "name": "Piano",
      "category": "keyboard"
    },
    {
      "id": "guitar",
      "name": "Guitar",
      "category": "strings"
    },
    {
      "id": "bass",
      "name": "Bass",
      "category": "strings"
    },
    {
      "id": "drums",
      "name": "Drums",
      "category": "percussion"
    },
    {
      "id": "saxophone",
      "name": "Saxophone",
      "category": "woodwind"
    },
    {
      "id": "trumpet",
      "name": "Trumpet",
      "category": "brass"
    }
  ]
}
```

**UI Notes:**
- Display as dropdown or button grid
- Can allow multiple instrumentalists to choose same instrument

---

### Join as Instrumentalist
**Endpoint:** `POST /api/session/<session_id>/instrumentalist/join`

**Description:** Instrumentalist joins the session

**Request Body:**
```json
{
  "name": "Alice"
}
```

**Response:**
```json
{
  "instrumentalist_id": "inst_001",
  "session_id": "ABC123XYZ",
  "message": "Joined session successfully"
}
```

**UI Notes:**
- Store instrumentalist_id in local storage
- Use for subsequent instrument selection
- Display welcome message with session name

---

### Select Instrument
**Endpoint:** `PUT /api/session/<session_id>/instrumentalist/<instrumentalist_id>/instrument`

**Description:** Instrumentalist chooses their instrument

**Request Body:**
```json
{
  "instrument": "piano"
}
```

**Response:**
```json
{
  "instrumentalist_id": "inst_001",
  "instrument": "piano",
  "message": "Instrument selected successfully"
}
```

**UI Notes:**
- Allow changing selection before generation
- Show confirmation of selection
- Display waiting message until sheet music ready

---

### Get All Instrumentalists
**Endpoint:** `GET /api/session/<session_id>/instrumentalists`

**Description:** List all instrumentalists in session

**Response:**
```json
{
  "instrumentalists": [
    {
      "id": "inst_001",
      "name": "Alice",
      "instrument": "piano",
      "has_sheet_music": false
    },
    {
      "id": "inst_002",
      "name": "Charlie",
      "instrument": "guitar",
      "has_sheet_music": false
    }
  ]
}
```

**UI Notes:**
- Display participant list to composer
- Show who has selected instruments
- Useful for session monitoring

---

## Listener Endpoints

### Get Musical Options
**Endpoint:** `GET /api/session/<session_id>/options`

**Description:** Get available keys, time signatures, and styles

**Response:**
```json
{
  "keys": [
    {"id": "C", "name": "C Major"},
    {"id": "Cm", "name": "C Minor"},
    {"id": "G", "name": "G Major"},
    {"id": "D", "name": "D Major"},
    {"id": "A", "name": "A Major"},
    {"id": "E", "name": "E Major"},
    {"id": "F", "name": "F Major"},
    {"id": "Bb", "name": "B♭ Major"},
    {"id": "Eb", "name": "E♭ Major"}
  ],
  "time_signatures": [
    {"id": "4/4", "name": "4/4 (Common Time)", "default": true},
    {"id": "3/4", "name": "3/4 (Waltz)"},
    {"id": "6/8", "name": "6/8"},
    {"id": "5/4", "name": "5/4"},
    {"id": "7/8", "name": "7/8"}
  ],
  "styles": [
    {"id": "jazz", "name": "Jazz"},
    {"id": "blues", "name": "Blues"},
    {"id": "rock", "name": "Rock"},
    {"id": "classical", "name": "Classical"},
    {"id": "funk", "name": "Funk"},
    {"id": "latin", "name": "Latin"},
    {"id": "pop", "name": "Pop"},
    {"id": "ballad", "name": "Ballad"}
  ]
}
```

**UI Notes:**
- Present as dropdowns or radio buttons
- Pre-select 4/4 time signature
- Show descriptions for each option

---

### Join as Listener
**Endpoint:** `POST /api/session/<session_id>/listener/join`

**Description:** Listener joins the session

**Request Body:**
```json
{
  "name": "Bob"
}
```

**Response:**
```json
{
  "listener_id": "list_001",
  "session_id": "ABC123XYZ",
  "message": "Joined session successfully"
}
```

**UI Notes:**
- Store listener_id in local storage
- Redirect to choice selection screen
- Show session name and timer

---

### Submit Listener Choices
**Endpoint:** `POST /api/session/<session_id>/listener/<listener_id>/choices`

**Description:** Listener submits their musical preferences

**Request Body:**
```json
{
  "key": "G",
  "time_signature": "4/4",
  "style": "jazz"
}
```

**Response:**
```json
{
  "listener_id": "list_001",
  "submitted": true,
  "message": "Choices submitted successfully. Waiting for other listeners."
}
```

**UI Notes:**
- Validate all fields before submission
- Disable form after submission
- Show "waiting for others" message
- Display timer countdown

---

### Get All Listeners
**Endpoint:** `GET /api/session/<session_id>/listeners`

**Description:** List all listeners and submission status

**Response:**
```json
{
  "listeners": [
    {
      "id": "list_001",
      "name": "Bob",
      "submitted": true,
      "submitted_at": "2025-10-03T14:33:00Z"
    },
    {
      "id": "list_002",
      "name": "Diana",
      "submitted": false
    }
  ],
  "total_submitted": 1,
  "total_listeners": 2
}
```

**UI Notes:**
- Show submission progress to composer
- Display who has/hasn't submitted
- Update in real-time via polling

---

## Sheet Music Generation

### Generate Sheet Music
**Endpoint:** `POST /api/sheet-music/generate`

**Description:** Generate sheet music using AI based on dynamic parameters

**Request Body:**
```json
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
```

**Response:**
```json
{
  "success": true,
  "data": {
    "title": "Generated Jazz Composition",
    "tempo": 120,
    "key": "C",
    "time_signature": "4/4",
    "style": "jazz",
    "mood": "happy",
    "structure": [
      "Intro (4 bars)",
      "Verse (8 bars)",
      "Chorus (4 bars)"
    ],
    "instruments": {
      "piano": {
        "notes": "C-E-G-C pattern, comping chords",
        "rhythm": "Quarter notes with syncopation",
        "chords": "Cmaj7-Am7-Dm7-G7",
        "dynamics": "mf",
        "technique": "Standard comping",
        "difficulty": "intermediate"
      },
      "guitar": {
        "notes": "Single-note melody line",
        "rhythm": "Swing eighths",
        "chords": "Cmaj7-Am7-Dm7-G7",
        "dynamics": "mf",
        "technique": "Fingerpicking",
        "difficulty": "intermediate"
      }
    },
    "chord_progression": "I-vi-ii-V",
    "musical_notes": "Upbeat jazz with swing feel",
    "metadata": {
      "generated_at": "2025-10-03T14:35:30Z",
      "model_used": "gpt-4",
      "instruments": ["piano", "guitar"],
      "parameters": {
        "mood": "happy",
        "style": "jazz",
        "key": "C",
        "time_signature": "4/4",
        "tempo": 120,
        "complexity": "intermediate",
        "duration_bars": 16
      }
    },
    "generation_info": {
      "request_id": "abc12345",
      "generated_at": "2025-10-03T14:35:30Z",
      "parameters_used": {...},
      "validation_warnings": []
    }
  },
  "message": "Sheet music generated successfully"
}
```

**UI Notes:**
- Show loading spinner during generation (can take 10-30 seconds)
- Display generated structure and chord progression
- Render instrument parts with proper formatting
- Allow users to adjust parameters and regenerate
- Provide fallback responses if AI is unavailable

---

### Get Generation Options
**Endpoint:** `GET /api/sheet-music/options`

**Description:** Get available options for sheet music generation

**Response:**
```json
{
  "success": true,
  "data": {
    "instruments": [
      {"id": "piano", "name": "Piano", "category": "keyboard"},
      {"id": "guitar", "name": "Guitar", "category": "strings"},
      {"id": "bass", "name": "Bass", "category": "strings"},
      {"id": "drums", "name": "Drums", "category": "percussion"},
      {"id": "saxophone", "name": "Saxophone", "category": "woodwind"},
      {"id": "trumpet", "name": "Trumpet", "category": "brass"}
    ],
    "moods": [
      {"id": "happy", "name": "Happy", "description": "Upbeat and cheerful"},
      {"id": "sad", "name": "Sad", "description": "Melancholic and emotional"},
      {"id": "energetic", "name": "Energetic", "description": "High energy and dynamic"},
      {"id": "calm", "name": "Calm", "description": "Peaceful and relaxed"}
    ],
    "styles": [
      {"id": "jazz", "name": "Jazz", "description": "Improvisational and swing-based"},
      {"id": "rock", "name": "Rock", "description": "Electric guitars and driving rhythms"},
      {"id": "classical", "name": "Classical", "description": "Traditional orchestral music"},
      {"id": "blues", "name": "Blues", "description": "12-bar progression and soulful melodies"}
    ],
    "keys": [
      {"id": "C", "name": "C Major", "sharps_flats": "No sharps or flats"},
      {"id": "G", "name": "G Major", "sharps_flats": "1 sharp (F#)"},
      {"id": "D", "name": "D Major", "sharps_flats": "2 sharps (F#, C#)"}
    ],
    "time_signatures": [
      {"id": "4/4", "name": "4/4 (Common Time)", "description": "Four beats per measure"},
      {"id": "3/4", "name": "3/4 (Waltz)", "description": "Three beats per measure"},
      {"id": "6/8", "name": "6/8", "description": "Compound duple time"}
    ],
    "complexity_levels": [
      {"id": "beginner", "name": "Beginner", "description": "Simple melodies and basic chords"},
      {"id": "intermediate", "name": "Intermediate", "description": "Moderate difficulty with some technique"},
      {"id": "advanced", "name": "Advanced", "description": "Complex harmonies and advanced techniques"}
    ],
    "defaults": {
      "mood": "happy",
      "style": "jazz",
      "key": "C",
      "time_signature": "4/4",
      "complexity": "intermediate",
      "duration_bars": 16
    }
  },
  "message": "Available options retrieved successfully"
}
```

**UI Notes:**
- Use this data to populate dropdowns and form fields
- Show descriptions to help users understand options
- Pre-select default values
- Group instruments by category for better UX

---

### Validate Parameters
**Endpoint:** `POST /api/sheet-music/validate`

**Description:** Validate sheet music generation parameters without generating

**Request Body:**
```json
{
  "instruments": ["piano", "guitar"],
  "mood": "happy",
  "style": "jazz",
  "key": "C",
  "time_signature": "4/4",
  "complexity": "intermediate",
  "duration_bars": 16
}
```

**Response:**
```json
{
  "success": true,
  "valid": true,
  "errors": [],
  "warnings": [
    "Unknown instrument: invalid_instrument"
  ],
  "message": "Parameters validated successfully"
}
```

**UI Notes:**
- Use for real-time validation as user types
- Show errors immediately
- Display warnings for unusual but valid choices
- Prevent submission if validation fails

---

### Sheet Music Health Check
**Endpoint:** `GET /api/sheet-music/health`

**Description:** Check the status of the sheet music generation service

**Response:**
```json
{
  "status": "healthy",
  "service": "Sheet Music Generation",
  "openai_configured": true,
  "model": "gpt-4",
  "message": "Sheet music service is operational"
}
```

**UI Notes:**
- Use to check if AI generation is available
- Show appropriate UI based on service status
- Display fallback message if OpenAI is not configured

---

---

## Data Models

### Session State
```
waiting → collecting → processing → completed
                    ↓
                  expired
```

### Weighted Average Calculation
- Each listener choice gets equal weight (1/n where n = total listeners)
- For keys: Most selected key wins (mode)
- For time signature: Most selected wins (mode)
- For style: Most selected wins (mode)
- Ties: Random selection or first submitted wins

---

## Error Handling

### Standard Error Response
```json
{
  "error": {
    "code": "SESSION_NOT_FOUND",
    "message": "Session ABC123XYZ does not exist or has expired",
    "status": 404
  }
}
```

### Common Error Codes
- `SESSION_NOT_FOUND` (404)
- `SESSION_EXPIRED` (410)
- `INVALID_SESSION_STATE` (400)
- `SUBMISSION_DEADLINE_PASSED` (403)
- `INVALID_INSTRUMENT` (400)
- `INVALID_MUSICAL_CHOICE` (400)
- `INSTRUMENTALIST_NOT_FOUND` (404)
- `LISTENER_NOT_FOUND` (404)
- `LLM_GENERATION_FAILED` (500)
- `VALIDATION_ERROR` (422)

**UI Notes:**
- Display user-friendly error messages
- Handle session expiry gracefully
- Redirect on session not found
- Show retry option for 500 errors

---

## UI Flow Guide

### Composer Flow
1. **Create Session Page**
   - Form: composer name, session name, instruments list, timeout
   - Call: `POST /api/session/create`
   - Display: Session ID (QR code or shareable link)

2. **Session Dashboard**
   - Poll: `GET /api/session/<session_id>` every 3 seconds
   - Display: Instrumentalists joined, listeners joined/submitted
   - Button: Start collection phase → `POST /api/session/<session_id>/start`
   - Display: Countdown timer
   - Auto-trigger or manual: `POST /api/session/<session_id>/generate`

3. **Results Page**
   - Display: Final musical parameters (key, signature, tempo, style)
   - List: All instrumentalists with download links
   - Call: `GET /api/session/<session_id>/instrumentalists`

### Instrumentalist Flow
1. **Join Page**
   - Input: Name, Session ID
   - Call: `POST /api/session/<session_id>/instrumentalist/join`
   - Store: instrumentalist_id

2. **Instrument Selection Page**
   - Call: `GET /api/session/<session_id>/instruments`
   - Display: Instrument options
   - Call: `PUT /api/session/<session_id>/instrumentalist/<id>/instrument`

3. **Waiting Page**
   - Poll: `GET /api/session/<session_id>/status`
   - Display: "Waiting for sheet music generation..."
   - Auto-redirect when status = "completed"

4. **Sheet Music Display**
   - Call: `GET /api/session/<session_id>/instrumentalist/<id>/sheet`
   - Render: Sheet music (SVG or MusicXML renderer)
   - Display: Key, tempo, time signature
   - Button: Download PDF

### Listener Flow
1. **Join Page**
   - Input: Name, Session ID
   - Call: `POST /api/session/<session_id>/listener/join`
   - Store: listener_id

2. **Choice Selection Page**
   - Call: `GET /api/session/<session_id>/options`
   - Display: Dropdowns for key, time signature, style
   - Display: Countdown timer
   - Call: `POST /api/session/<session_id>/listener/<id>/choices`

3. **Waiting Page**
   - Poll: `GET /api/session/<session_id>/status`
   - Display: "X/Y listeners submitted"
   - Display: "Sheet music will be ready soon..."
   - Auto-redirect when status = "completed"

4. **Results Page**
   - Display: Final chosen parameters
   - Display: "Thank you for participating!"
   - Optional: Preview of generated music

---

## WebSocket Alternative (Future Enhancement)

For real-time updates without polling:

**WebSocket Endpoint:** `ws://localhost:5000/ws/session/<session_id>`

**Events:**
- `listener_joined`
- `instrumentalist_joined`
- `listener_submitted`
- `timer_update`
- `generation_started`
- `generation_completed`
- `session_expired`

---

## Testing Endpoints

Use tools like Postman, Insomnia, or curl for testing:

```bash
# Create session
curl -X POST http://localhost:5000/api/session/create \
  -H "Content-Type: application/json" \
  -d '{"composer_name":"Test","session_name":"Test Session","submission_timeout":300,"available_instruments":["piano","guitar"]}'

# Join as listener
curl -X POST http://localhost:5000/api/session/ABC123/listener/join \
  -H "Content-Type: application/json" \
  -d '{"name":"Bob"}'

# Submit choices
curl -X POST http://localhost:5000/api/session/ABC123/listener/list_001/choices \
  -H "Content-Type: application/json" \
  -d '{"key":"G","time_signature":"4/4","style":"jazz"}'
```

---

## Configuration & Environment Variables

```env
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here
OPENAI_API_KEY=sk-...
SESSION_TIMEOUT=3600
MAX_INSTRUMENTALISTS=10
MAX_LISTENERS=20
CORS_ORIGINS=*
```

---

## Notes for Frontend Development

### Recommended Libraries
- **HTTP Client**: axios or fetch API
- **State Management**: React Context/Redux or Vue Vuex
- **Sheet Music Rendering**: OpenSheetMusicDisplay, abcjs, or VexFlow
- **Timer**: Custom hook/composable with setInterval
- **Routing**: React Router or Vue Router

### Key Considerations
- Session ID should be in URL for easy sharing
- Implement proper loading states
- Handle network errors gracefully
- Store participant IDs in localStorage to persist across refreshes
- Mobile-responsive design
- Accessibility (ARIA labels, keyboard navigation)

### Example URL Structure
```
/composer/create
/composer/session/:sessionId
/instrumentalist/join/:sessionId
/instrumentalist/session/:sessionId
/listener/join/:sessionId
/listener/session/:sessionId
/results/:sessionId
```

---

## Version History
- **v1.0** (2025-10-03): Initial API specification

