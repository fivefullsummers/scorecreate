# ScoreCreate - Quick Reference Guide

Quick access to common information during development.

---

## 📁 Project Files

| File | Purpose |
|------|---------|
| `README.md` | Project overview & quick start |
| `PROJECT_CHECKLIST.md` | Task tracking with checkboxes |
| `API_DOCUMENTATION.md` | Complete API endpoint reference |
| `ARCHITECTURE.md` | Technical architecture details |
| `QUICK_REFERENCE.md` | This file - quick lookups |

---

## 🚀 Quick Start Commands

```bash
# Setup
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS/Linux
pip install -r requirements.txt
cp .env.example .env           # Edit with your API keys

# Run
python app.py

# Test API
curl http://localhost:5000/api/session/create
```

---

## 📍 Key API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/session/create` | Create session |
| GET | `/api/session/<id>` | Get session details |
| POST | `/api/session/<id>/start` | Start timer |
| POST | `/api/session/<id>/instrumentalist/join` | Join as player |
| PUT | `/api/session/<id>/instrumentalist/<id>/instrument` | Choose instrument |
| POST | `/api/session/<id>/listener/join` | Join as listener |
| POST | `/api/session/<id>/listener/<id>/choices` | Submit choices |
| POST | `/api/session/<id>/generate` | Generate music |
| GET | `/api/session/<id>/instrumentalist/<id>/sheet` | Get sheet music |

Full details → [API_DOCUMENTATION.md](API_DOCUMENTATION.md)

---

## 🎵 Musical Options

### Keys
`C`, `Cm`, `G`, `D`, `A`, `E`, `F`, `Bb`, `Eb`

### Time Signatures
`4/4` (default), `3/4`, `6/8`, `5/4`, `7/8`

### Styles/Genres
`jazz`, `blues`, `rock`, `classical`, `funk`, `latin`, `pop`, `ballad`

### Instruments
`piano`, `guitar`, `bass`, `drums`, `saxophone`, `trumpet`, `violin`, `cello`, `flute`, `clarinet`

---

## 🔧 Session States

```
waiting → collecting → processing → completed
                    ↓
                  expired
```

- **waiting**: Session created, participants joining
- **collecting**: Timer active, accepting submissions
- **processing**: LLM generating sheet music
- **completed**: Sheet music ready
- **expired**: Session closed/timeout

---

## 📊 Data Models Quick View

### Session
```python
{
    "session_id": "ABC123XYZ",
    "status": "collecting",
    "composer_name": "John",
    "submission_deadline": datetime,
    "instrumentalists": {...},
    "listeners": {...}
}
```

### Instrumentalist
```python
{
    "id": "inst_001",
    "name": "Alice",
    "instrument": "piano",
    "joined_at": datetime
}
```

### Listener
```python
{
    "id": "list_001",
    "name": "Bob",
    "submitted": True,
    "choices": {
        "key": "G",
        "time_signature": "4/4",
        "style": "jazz"
    }
}
```

---

## 🗂️ Project Structure

```
scorecreate/
├── app.py                    # Main entry point
├── requirements.txt          # Dependencies
├── .env                      # Environment variables
├── config/
│   └── config.py            # Configuration
├── models/                  # Data models
├── routes/                  # API endpoints
├── services/                # Business logic
├── utils/                   # Helpers & validators
├── storage/                 # Data storage
└── tests/                   # Unit & integration tests
```

---

## ⚙️ Environment Variables

```env
OPENAI_API_KEY=sk-...
FLASK_ENV=development
SECRET_KEY=your-secret-key
SESSION_TIMEOUT=3600
DEFAULT_SUBMISSION_TIMEOUT=300
MAX_INSTRUMENTALISTS=10
MAX_LISTENERS=20
```

---

## 🧪 Testing Examples

### Create Session
```bash
curl -X POST http://localhost:5000/api/session/create \
  -H "Content-Type: application/json" \
  -d '{
    "composer_name": "Test",
    "session_name": "Test Session",
    "submission_timeout": 300,
    "available_instruments": ["piano", "guitar"]
  }'
```

### Join as Listener
```bash
curl -X POST http://localhost:5000/api/session/ABC123/listener/join \
  -H "Content-Type: application/json" \
  -d '{"name": "Bob"}'
```

### Submit Choices
```bash
curl -X POST http://localhost:5000/api/session/ABC123/listener/list_001/choices \
  -H "Content-Type: application/json" \
  -d '{
    "key": "G",
    "time_signature": "4/4",
    "style": "jazz"
  }'
```

---

## 🚨 Common HTTP Status Codes

- `200` - Success
- `201` - Created
- `400` - Bad Request (validation error)
- `403` - Forbidden (deadline passed)
- `404` - Not Found (session/user doesn't exist)
- `410` - Gone (session expired)
- `422` - Unprocessable Entity
- `500` - Internal Server Error

---

## 🎯 Implementation Phases

1. **Setup** (2-3h) - Flask app, session creation
2. **Participants** (2-3h) - Join & selection endpoints
3. **Timer** (2-3h) - Submission deadlines
4. **Averaging** (1-2h) - Weighted calculations
5. **LLM** (3-4h) - ChatGPT integration
6. **Sheet Music** (4-5h) - Generation & display
7. **Polish** (2-3h) - Error handling & tests

Full checklist → [PROJECT_CHECKLIST.md](PROJECT_CHECKLIST.md)

---

## 🔍 Debugging Tips

### Check Session State
```bash
curl http://localhost:5000/api/session/ABC123/status
```

### View All Listeners
```bash
curl http://localhost:5000/api/session/ABC123/listeners
```

### View All Instrumentalists
```bash
curl http://localhost:5000/api/session/ABC123/instrumentalists
```

### Check Logs
- Look for errors in Flask console output
- Validate JSON requests with online validators
- Use Postman for easier API testing

---

## 📚 Key Files to Reference During Development

### When implementing endpoints:
→ [API_DOCUMENTATION.md](API_DOCUMENTATION.md)

### When tracking progress:
→ [PROJECT_CHECKLIST.md](PROJECT_CHECKLIST.md)

### When designing architecture:
→ [ARCHITECTURE.md](ARCHITECTURE.md)

### When setting up project:
→ [README.md](README.md)

---

## 🎨 Frontend Integration Points

### URL Structure
```
/composer/create
/composer/session/:sessionId
/instrumentalist/join/:sessionId
/listener/join/:sessionId
/sheet/:sessionId/:instrumentalistId
```

### State Management
Store in localStorage/state:
- `session_id`
- `instrumentalist_id` or `listener_id`
- Current user type (composer/instrumentalist/listener)

### Polling Intervals
- Session status: Every 2-3 seconds
- Timer updates: Every 1 second
- Participant list: Every 5 seconds

---

## 🧮 Weighted Average Logic

```python
# Mode-based (most votes wins)
from collections import Counter

def get_most_common(choices, key_field):
    values = [c[key_field] for c in choices]
    most_common = Counter(values).most_common(1)
    return most_common[0][0] if most_common else default_value
```

---

## 🤖 LLM Prompt Template

```
Generate sheet music for a collaborative session:
- Key: {key}
- Time Signature: {time_signature}
- Style: {style}
- Instruments: {instruments}

Provide:
1. Tempo (BPM)
2. Chord progression
3. Specific part for each instrument

Output as JSON.
```

---

## 📦 Package Management

### Install New Package
```bash
pip install package-name
pip freeze > requirements.txt
```

### Update All Packages
```bash
pip install --upgrade -r requirements.txt
```

---

## 🔐 Security Checklist

- [ ] Validate all inputs
- [ ] Sanitize user names
- [ ] Check session_id format (alphanumeric, 9 chars)
- [ ] Limit string lengths
- [ ] Rate limit API calls
- [ ] Auto-expire old sessions
- [ ] Limit max participants per session

---

## 📈 Performance Targets

- Session creation: < 100ms
- Join endpoint: < 50ms
- LLM generation: < 30 seconds
- Sheet music retrieval: < 200ms
- Support 10 concurrent sessions

---

## 🛠️ Useful Python Snippets

### Generate Session ID
```python
import string
import random

def generate_session_id(length=9):
    chars = string.ascii_uppercase + string.digits
    return ''.join(random.choice(chars) for _ in range(length))
```

### Calculate Deadline
```python
from datetime import datetime, timedelta

def get_deadline(timeout_seconds):
    return datetime.utcnow() + timedelta(seconds=timeout_seconds)
```

### Check if Expired
```python
def is_expired(deadline):
    return datetime.utcnow() > deadline
```

---

## 🎓 Learning Resources

- [Flask Docs](https://flask.palletsprojects.com/)
- [OpenAI API](https://platform.openai.com/docs)
- [REST API Design](https://restfulapi.net/)
- [MusicXML](https://www.musicxml.com/)

---

## ✅ Pre-Deployment Checklist

- [ ] All tests passing
- [ ] Environment variables set
- [ ] Error handling implemented
- [ ] API documentation updated
- [ ] Security measures in place
- [ ] Logging configured
- [ ] CORS configured for frontend domain
- [ ] Rate limiting enabled

---

## 🐛 Common Issues & Solutions

### Issue: CORS errors
**Solution**: Check Flask-CORS configuration, ensure frontend domain in CORS_ORIGINS

### Issue: OpenAI API errors
**Solution**: Verify API key in .env, check rate limits, handle timeouts

### Issue: Session not found
**Solution**: Check session expiry logic, verify session_id format

### Issue: Timer not working
**Solution**: Ensure deadline calculation correct, check timezone handling

---

**Quick Tip**: Keep this file open while coding for fast reference!

---

Last Updated: October 3, 2025

