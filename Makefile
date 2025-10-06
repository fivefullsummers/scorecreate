.PHONY: help build up down restart logs shell test clean install dev

help:
	@echo "ScoreCreate - Available Commands:"
	@echo "  make install    - Install Python dependencies locally"
	@echo "  make dev        - Run Flask app locally (without Docker)"
	@echo "  make build      - Build Docker images"
	@echo "  make up         - Start Docker containers"
	@echo "  make down       - Stop Docker containers"
	@echo "  make restart    - Restart Docker containers"
	@echo "  make logs       - View container logs"
	@echo "  make shell      - Open shell in API container"
	@echo "  make test       - Run tests"
	@echo "  make clean      - Clean up containers and volumes"

install:
	pip install -r requirements.txt

dev:
	python app.py

build:
	docker-compose build

up:
	docker-compose up -d
	@echo "API running at http://localhost:5000"

down:
	docker-compose down

restart:
	docker-compose restart

logs:
	docker-compose logs -f api

shell:
	docker-compose exec api /bin/bash

test:
	pytest tests/ -v

clean:
	docker-compose down -v
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

