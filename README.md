# ScoreCreate - Collaborative Music Generation Platform

A Flask-based API that enables collaborative music creation sessions where composers, instrumentalists, and listeners work together to generate personalized sheet music powered by AI.

## 🎵 Overview

ScoreCreate allows groups to collectively create music in real-time:

- **Composers** create sessions and choose available instruments
- **Instrumentalists** join sessions and select their instruments
- **Listeners** democratically choose musical parameters (key, time signature, style/genre)
- **AI (ChatGPT)** generates personalized sheet music for each instrumentalist based on collective decisions

## 📋 Documentation

This project includes comprehensive planning documents:

| Document | Purpose |
|----------|---------|
| **[PROJECT_CHECKLIST.md](PROJECT_CHECKLIST.md)** | Implementation task tracking with checkboxes |
| **[API_DOCUMENTATION.md](API_DOCUMENTATION.md)** | Complete API reference for frontend developers |
| **[ARCHITECTURE.md](ARCHITECTURE.md)** | Technical architecture and implementation details |
| **README.md** | This file - project overview and quick start |

## 🚀 Quick Start

### Prerequisites

- **Docker & Docker Compose** (recommended) OR
- Python 3.9+ and pip (for local development)
- OpenAI API key

### Option 1: Docker (Recommended) 🐳

```bash
# 1. Copy environment file
cp .env.example .env

# 2. Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-your-actual-key-here

# 3. Build and start
docker-compose up --build

# The API will be available at http://localhost:5000
```

**Using Make (if available):**
```bash
make build && make up
```

See [DOCKER_GUIDE.md](DOCKER_GUIDE.md) for complete Docker documentation.

### Option 2: Local Development

```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment variables
cp .env.example .env
# Edit .env with your OpenAI API key

# 5. Run the application
python app.py

# The API will be available at http://localhost:5000
```

### Verify Setup

Test that everything is working:
```bash
# In a new terminal
python test_setup.py
```

Or manually:
```bash
curl http://localhost:5000/api/health
```

## 🏗️ Project Status

**Current Phase**: Core Setup Complete ✅

### ✅ Completed
- [x] Project planning and architecture design
- [x] API endpoint specification
- [x] Data model design
- [x] Implementation checklist creation
- [x] Project scaffolding (Dockerfile, docker-compose, app.py)
- [x] Basic Flask application with error handling
- [x] Health check and root endpoints

### 🔄 In Progress
- [ ] Session management endpoints
- [ ] Data models implementation
- [ ] Storage layer

### 📅 Upcoming
- [ ] Instrumentalist and listener endpoints
- [ ] LLM integration
- [ ] Sheet music generation
- [ ] Testing and deployment

See [PROJECT_CHECKLIST.md](PROJECT_CHECKLIST.md) for detailed progress tracking.

## 🎯 Key Features

### Session-Based Workflow
1. Composer creates a session with custom instruments
2. Instrumentalists and listeners join using session ID
3. Timer-based submission window for listener choices
4. Weighted averaging of all listener selections
5. AI-generated sheet music personalized for each instrument
6. Browser-displayable music notation

### Democratic Music Creation
- Each listener's vote counts equally
- Weighted average determines final musical parameters
- No login required - simple session-based access
- Real-time participation tracking

### AI-Powered Composition
- ChatGPT generates appropriate musical content
- Tempo automatically determined by style/genre
- Personalized parts for each instrument
- Professional music notation output

## 📡 API Endpoints Preview

### Session Management
- `POST /api/session/create` - Create new session
- `GET /api/session/<id>` - Get session details
- `POST /api/session/<id>/start` - Start submission timer

### Instrumentalist
- `POST /api/session/<id>/instrumentalist/join` - Join as player
- `PUT /api/session/<id>/instrumentalist/<id>/instrument` - Choose instrument
- `GET /api/session/<id>/instrumentalist/<id>/sheet` - Get sheet music

### Listener
- `POST /api/session/<id>/listener/join` - Join as listener
- `POST /api/session/<id>/listener/<id>/choices` - Submit musical choices
- `GET /api/session/<id>/options` - Get available options

See [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for complete endpoint reference with request/response examples.

## 🛠️ Technology Stack

### Backend
- **Flask** - Web framework
- **OpenAI API** - AI music generation
- **Python 3.9+** - Programming language

### Planned Frontend (separate repository)
- React/Vue.js for UI
- OpenSheetMusicDisplay for music rendering
- Axios for API communication

### Data Storage
- In-memory storage (MVP)
- Redis (planned for production)

## 📊 Architecture

```
Frontend UI
    ↓
Flask REST API
    ↓
Business Logic (Session Management, Averaging)
    ↓
OpenAI Integration → Sheet Music Generator
    ↓
Music Notation Output
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed system design.

## 🔐 Security Notes

- **No authentication required** (MVP/demo purposes)
- Session IDs are randomly generated (9+ characters)
- Rate limiting recommended for production
- Input validation on all endpoints
- Sessions auto-expire after timeout

## 🧪 Testing

```bash
# Run unit tests (once implemented)
pytest tests/

# Run specific test file
pytest tests/test_session_routes.py

# With coverage
pytest --cov=. tests/
```

## 📦 Dependencies

Core dependencies (will be in requirements.txt):
- Flask - Web framework
- Flask-CORS - Cross-origin support
- openai - OpenAI API client
- python-dotenv - Environment variable management

See full list in `requirements.txt` (to be created).

## 🚢 Deployment

### Development
```bash
python app.py
```

### Production Options
- **Heroku**: Easy deployment with Procfile
- **Docker**: Containerized deployment
- **Traditional VPS**: Gunicorn + Nginx

See [ARCHITECTURE.md](ARCHITECTURE.md) deployment section for details.

## 📝 Development Workflow

1. **Review Documentation**: Start with [PROJECT_CHECKLIST.md](PROJECT_CHECKLIST.md)
2. **Follow Phases**: Implement features in order (Phase 1 → Phase 13)
3. **Check Off Tasks**: Mark completed tasks in checklist
4. **Test Endpoints**: Use Postman/curl to test as you build
5. **Update Docs**: Keep documentation current

## 🎨 Frontend Integration

Frontend developers should:
1. Read [API_DOCUMENTATION.md](API_DOCUMENTATION.md) thoroughly
2. Follow the UI Flow Guide for each user type
3. Implement proper error handling
4. Use polling or WebSocket for real-time updates
5. Render sheet music with appropriate library

Example frontend repository structure:
```
frontend/
├── src/
│   ├── pages/
│   │   ├── ComposerDashboard.jsx
│   │   ├── InstrumentalistView.jsx
│   │   └── ListenerView.jsx
│   ├── components/
│   │   ├── SheetMusicDisplay.jsx
│   │   └── SessionTimer.jsx
│   └── services/
│       └── api.js
```

## 🤝 Contributing

This is currently a planning and development project. Once core functionality is implemented, contribution guidelines will be added.

## 📄 License

[To be determined]

## 👥 Team

- **Project Type**: Educational/Demo Application
- **Purpose**: Collaborative music creation with AI

## 📞 Support

For questions about:
- **API Endpoints**: See [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
- **Implementation**: See [PROJECT_CHECKLIST.md](PROJECT_CHECKLIST.md)
- **Architecture**: See [ARCHITECTURE.md](ARCHITECTURE.md)

## 🗺️ Roadmap

### Phase 1 (MVP) - Current Focus
- Core API implementation
- Basic session management
- LLM integration
- Sheet music generation

### Phase 2 (Enhancement)
- WebSocket for real-time updates
- Redis for persistence
- Improved music generation
- Better error handling

### Phase 3 (Production)
- User authentication (optional)
- Session history
- Advanced musical parameters
- Mobile app

## 🎓 Learning Resources

Helpful resources for understanding the project:
- [Flask Documentation](https://flask.palletsprojects.com/)
- [OpenAI API Guide](https://platform.openai.com/docs)
- [MusicXML Format](https://www.musicxml.com/)
- [RESTful API Design](https://restfulapi.net/)

---

## Next Steps

1. ✅ **Documentation Complete** - Planning documents are ready
2. ⏭️ **Start Implementation** - Begin with Phase 1 in [PROJECT_CHECKLIST.md](PROJECT_CHECKLIST.md)
3. 🔧 **Setup Project Structure** - Create folders and base files
4. 🎯 **Implement Core Features** - Follow the checklist systematically

Ready to start coding? Begin with:
```bash
# Create project structure
mkdir -p models routes services utils storage tests config

# Create requirements.txt
# (See ARCHITECTURE.md for dependencies)

# Start implementing app.py
# (Follow Phase 1 of PROJECT_CHECKLIST.md)
```

---

**Status**: 📋 Planning Phase Complete - Ready for Implementation

**Last Updated**: October 3, 2025

