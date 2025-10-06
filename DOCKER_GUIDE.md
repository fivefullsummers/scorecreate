# Docker Guide for ScoreCreate

## Quick Start with Docker

### Prerequisites
- Docker Desktop installed (includes Docker Compose)
- OpenAI API key

### Setup Steps

1. **Copy environment file**
   ```bash
   cp .env.example .env
   ```

2. **Edit .env file with your API key**
   ```bash
   # Open .env and add your OpenAI API key
   OPENAI_API_KEY=sk-your-actual-api-key-here
   ```

3. **Build and start containers**
   ```bash
   docker-compose up --build
   ```

   Or using Make:
   ```bash
   make build
   make up
   ```

4. **Access the API**
   - API: http://localhost:5000
   - Health check: http://localhost:5000/api/health
   - API root: http://localhost:5000/api

### Common Docker Commands

#### Build the image
```bash
docker-compose build
```

#### Start containers (detached mode)
```bash
docker-compose up -d
```

#### Stop containers
```bash
docker-compose down
```

#### View logs
```bash
docker-compose logs -f api
```

#### Restart containers
```bash
docker-compose restart
```

#### Access container shell
```bash
docker-compose exec api /bin/bash
```

#### Stop and remove volumes (clean slate)
```bash
docker-compose down -v
```

### Using Makefile Commands

If you have `make` installed, you can use these shortcuts:

```bash
make help       # Show all available commands
make build      # Build Docker images
make up         # Start containers
make down       # Stop containers
make restart    # Restart containers
make logs       # View logs
make shell      # Open shell in container
make clean      # Clean everything
```

### Development Workflow

#### Hot Reloading
The docker-compose.yml mounts your source code as a volume, so changes are reflected immediately:

```yaml
volumes:
  - .:/app  # Your changes are synced automatically
```

Just edit your code and Flask will auto-reload!

#### Debugging

View real-time logs:
```bash
docker-compose logs -f api
```

Access Python shell in container:
```bash
docker-compose exec api python
```

### Environment Variables

Configure via `.env` file:

```env
FLASK_ENV=development
FLASK_DEBUG=True
OPENAI_API_KEY=sk-...
SESSION_TIMEOUT=3600
DEFAULT_SUBMISSION_TIMEOUT=300
MAX_INSTRUMENTALISTS=10
MAX_LISTENERS=20
```

### Docker Compose Services

#### API Service
- **Port**: 5000
- **Container name**: scorecreate-api
- **Health check**: /api/health endpoint
- **Volumes**: Source code, logs, generated sheets

#### Redis (Optional - Currently Commented Out)
Uncomment in docker-compose.yml when ready to use:
```yaml
redis:
  image: redis:7-alpine
  ports:
    - "6379:6379"
```

### Data Persistence

Docker volumes are used to persist data:

- `sheet_music_data`: Generated sheet music files
- `logs_data`: Application logs
- `redis_data`: Redis data (when enabled)

### Testing in Docker

Run tests inside container:
```bash
docker-compose exec api pytest tests/ -v
```

Or with coverage:
```bash
docker-compose exec api pytest --cov=. tests/
```

### Production Deployment

#### Build for production
```dockerfile
# Use production environment
FLASK_ENV=production
FLASK_DEBUG=False
```

#### Use Gunicorn
Update Dockerfile CMD:
```dockerfile
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

Add to requirements.txt:
```
gunicorn==21.2.0
```

### Troubleshooting

#### Container won't start
```bash
# Check logs
docker-compose logs api

# Rebuild from scratch
docker-compose down -v
docker-compose build --no-cache
docker-compose up
```

#### Port already in use
Change port in docker-compose.yml:
```yaml
ports:
  - "5001:5000"  # Use 5001 instead
```

#### Can't connect to API
- Ensure container is running: `docker-compose ps`
- Check health: `curl http://localhost:5000/api/health`
- View logs: `docker-compose logs api`

#### Permission issues with volumes (Linux)
```bash
# Fix permissions
sudo chown -R $USER:$USER logs/ generated_sheets/
```

### Docker Health Check

The API includes a health check that runs every 30 seconds:

```bash
# Check health status
docker-compose ps

# Should show "healthy" in STATUS column
```

### Performance Tuning

#### Increase Gunicorn workers for production
```dockerfile
CMD ["gunicorn", "-w", "8", "-b", "0.0.0.0:5000", "--timeout", "120", "app:app"]
```

#### Enable Redis for better session management
Uncomment Redis service in docker-compose.yml and update session storage code.

### Network Configuration

Containers communicate via `scorecreate-network`:

```yaml
networks:
  scorecreate-network:
    driver: bridge
```

### Useful Docker Tips

#### Check resource usage
```bash
docker stats scorecreate-api
```

#### Clean up unused images
```bash
docker system prune -a
```

#### Export logs
```bash
docker-compose logs api > api_logs.txt
```

#### Backup volumes
```bash
docker run --rm -v scorecreate_sheet_music_data:/data -v $(pwd):/backup ubuntu tar czf /backup/sheets_backup.tar.gz /data
```

---

## Development Without Docker

If you prefer to run without Docker:

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (macOS/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Edit .env with your API key

# Run the app
python app.py
```

Or using Make:
```bash
make install
make dev
```

---

**Note**: Docker setup is recommended for consistency across development environments and easier deployment!

