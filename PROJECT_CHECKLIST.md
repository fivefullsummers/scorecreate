# ScoreCreate - Project Implementation Checklist

## Project Overview
A Flask-based collaborative music creation app where composers create sessions, instrumentalists choose instruments, and listeners collectively decide musical parameters (key, time signature, style). An LLM generates personalized sheet music for each instrumentalist.

---

## Phase 1: Project Setup & Configuration
- [ ] Initialize Flask project structure
- [ ] Create requirements.txt with dependencies
- [ ] Set up virtual environment
- [ ] Configure Flask app with CORS support
- [ ] Set up environment variables for API keys
- [ ] Create basic project directory structure
- [ ] Initialize configuration file for app settings

---

## Phase 2: Data Models & Session Management
- [ ] Design session data structure
- [ ] Design instrumentalist data structure
- [ ] Design listener data structure
- [ ] Design musical parameters data structure
- [ ] Implement in-memory session storage (or Redis for production)
- [ ] Create session ID generation logic
- [ ] Implement session state management (waiting, collecting, processing, completed)
- [ ] Create session expiration/timeout logic

---

## Phase 3: Core API Endpoints - Session Management
- [ ] POST `/api/session/create` - Create new session (composer)
- [ ] GET `/api/session/<session_id>` - Get session details
- [ ] GET `/api/session/<session_id>/status` - Get current session status
- [ ] DELETE `/api/session/<session_id>` - Close/delete session
- [ ] POST `/api/session/<session_id>/start` - Start collection phase

---

## Phase 4: Core API Endpoints - Instrumentalist Interface
- [ ] GET `/api/session/<session_id>/instruments` - Get available instruments list
- [ ] POST `/api/session/<session_id>/instrumentalist/join` - Instrumentalist joins session
- [ ] PUT `/api/session/<session_id>/instrumentalist/<id>/instrument` - Choose instrument
- [ ] GET `/api/session/<session_id>/instrumentalists` - Get all instrumentalists in session

---

## Phase 5: Core API Endpoints - Listener Interface
- [ ] POST `/api/session/<session_id>/listener/join` - Listener joins session
- [ ] GET `/api/session/<session_id>/options` - Get available keys, signatures, styles
- [ ] POST `/api/session/<session_id>/listener/<id>/choices` - Submit listener choices
- [ ] GET `/api/session/<session_id>/listeners` - Get all listeners and their submission status

---

## Phase 6: Musical Logic & Weighted Averaging
- [ ] Implement key selection weighted average algorithm
- [ ] Implement time signature weighted average algorithm
- [ ] Implement style/genre weighted average algorithm
- [ ] Create musical parameters validation
- [ ] Implement tie-breaking logic for weighted averages
- [ ] Create function to aggregate all listener choices

---

## Phase 7: LLM Integration (ChatGPT/OpenAI)
- [ ] Set up OpenAI API client
- [ ] Design prompt template for music generation
- [ ] Create function to format session data for LLM
- [ ] Implement LLM call with error handling
- [ ] Parse LLM response for tempo and musical instructions
- [ ] Handle API rate limiting and retries
- [ ] Add fallback/error handling for LLM failures

---

## Phase 8: Sheet Music Generation
- [ ] Research sheet music format options (MusicXML, ABC notation, LilyPond)
- [ ] Implement sheet music generation logic per instrument
- [ ] Create personalized sheet music for each instrumentalist
- [ ] Format output for browser display (SVG, PDF, or web-friendly format)
- [ ] POST `/api/session/<session_id>/generate` - Trigger sheet music generation
- [ ] GET `/api/session/<session_id>/instrumentalist/<id>/sheet` - Retrieve sheet music

---

## Phase 9: Timer & Submission Management
- [ ] Implement countdown timer for listener submissions
- [ ] Create WebSocket or polling endpoint for real-time timer updates
- [ ] Auto-generate sheet music when timer expires
- [ ] Add manual trigger for composer to end collection early
- [ ] Implement submission deadline enforcement
- [ ] Handle late submissions gracefully

---

## Phase 10: Error Handling & Validation
- [ ] Add input validation for all endpoints
- [ ] Implement error response standardization
- [ ] Add session not found handling
- [ ] Add invalid state transition handling
- [ ] Validate instrument selections
- [ ] Validate musical parameter choices
- [ ] Add comprehensive error messages

---

## Phase 11: Testing & Quality Assurance
- [ ] Write unit tests for session management
- [ ] Write unit tests for weighted averaging logic
- [ ] Write integration tests for API endpoints
- [ ] Test LLM integration with mock responses
- [ ] Test timer functionality
- [ ] Test concurrent user scenarios
- [ ] Load testing with multiple sessions

---

## Phase 12: Documentation & Deployment Prep
- [ ] Complete API documentation
- [ ] Create UI integration guide
- [ ] Document environment variables
- [ ] Create deployment guide (Docker, Heroku, etc.)
- [ ] Write README with setup instructions
- [ ] Document LLM prompt engineering approach
- [ ] Create example request/response payloads

---

## Phase 13: Optional Enhancements
- [ ] Add session password/PIN for private sessions
- [ ] Implement WebSocket for real-time updates
- [ ] Add session history/replay feature
- [ ] Implement music playback preview
- [ ] Add export options (PDF, MIDI, etc.)
- [ ] Create admin dashboard for session monitoring
- [ ] Add analytics and usage metrics

---

## Notes & Decisions Log

### Technology Decisions
- **Flask**: Lightweight and suitable for API development
- **LLM**: OpenAI GPT-4 or GPT-3.5-turbo for music generation
- **Sheet Music Format**: To be decided (MusicXML recommended for compatibility)
- **Storage**: In-memory for MVP, Redis for production
- **Real-time Updates**: Polling for MVP, WebSocket for enhancement

### Key Design Decisions
- No authentication/login required (session-based only)
- Weighted averaging for democratic music choice
- LLM determines tempo based on style
- Time limit enforced for listener submissions
- Composer has control to create/start/end sessions

### Open Questions
- [ ] Maximum number of instrumentalists per session?
- [ ] Maximum number of listeners per session?
- [ ] Default timer duration?
- [ ] Sheet music complexity level?
- [ ] Should sessions persist after completion?
- [ ] Error recovery if LLM fails?

