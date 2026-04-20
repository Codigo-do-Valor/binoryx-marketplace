.PHONY: help setup up down install test lint format clean api-dev web-dev migrate

help:
	@echo "🚀 binoryx-marketplace - Development Commands"
	@echo ""
	@echo "Setup & Infrastructure:"
	@echo "  make setup           Install dependencies & initialize project"
	@echo "  make up              Start all services (docker-compose)"
	@echo "  make down            Stop all services"
	@echo ""
	@echo "Development:"
	@echo "  make api-dev         Start FastAPI server (with reload)"
	@echo "  make web-dev         Start Next.js dev server"
	@echo "  make migrate         Run database migrations"
	@echo ""
	@echo "Quality:"
	@echo "  make test            Run all tests (pytest)"
	@echo "  make lint            Check code quality (ruff + mypy)"
	@echo "  make format          Format code (black + isort)"
	@echo ""
	@echo "Maintenance:"
	@echo "  make install         Install/update dependencies"
	@echo "  make clean           Clean up temporary files"

setup:
	@echo "📦 Setting up binoryx-marketplace..."
	@echo "1. Installing backend dependencies..."
	cd backend && pip install -r requirements.txt
	@echo "2. Installing frontend dependencies..."
	cd frontend && npm install
	@echo "3. Copying environment variables..."
	@test -f .env || cp .env.example .env
	@echo "✅ Setup complete!"

up:
	@echo "🐳 Starting docker-compose..."
	docker-compose up -d
	@echo "✅ Services running!"
	@echo "   API: http://localhost:8000"
	@echo "   Docs: http://localhost:8000/docs"
	@echo "   Web: http://localhost:3000"
	@echo "   DB: localhost:5432"
	@echo "   Redis: localhost:6379"

down:
	@echo "🛑 Stopping docker-compose..."
	docker-compose down

install:
	@echo "📦 Installing dependencies..."
	cd backend && pip install --upgrade -r requirements.txt
	cd frontend && npm install

test:
	@echo "🧪 Running tests..."
	cd backend && pytest tests/ -v --cov=app --cov-report=html

lint:
	@echo "🔍 Linting code..."
	cd backend && ruff check . && mypy app

format:
	@echo "✨ Formatting code..."
	cd backend && black . && isort .

clean:
	@echo "🧹 Cleaning up..."
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache .mypy_cache .ruff_cache
	rm -rf backend/.coverage htmlcov/
	@echo "✅ Clean complete!"

api-dev:
	@echo "🚀 Starting FastAPI development server..."
	cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

web-dev:
	@echo "🚀 Starting Next.js development server..."
	cd frontend && npm run dev

migrate:
	@echo "🔄 Running database migrations..."
	cd backend && alembic upgrade head
