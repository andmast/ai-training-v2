# RewardOps Analytics POC - Development Makefile
# Task 2: Test-Driven Development Setup

.PHONY: help install-backend install-frontend install test-backend test-frontend test lint format clean dev-backend dev-frontend dev

# Default target
help: ## Show this help message
	@echo "RewardOps Analytics POC - Available Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# Installation targets
install: install-backend install-frontend ## Install all dependencies

install-backend: ## Install Python backend dependencies
	@echo "Installing backend dependencies..."
	cd backend && test -d venv || python3 -m venv venv
	cd backend && source venv/bin/activate && python3 -m pip install --upgrade pip
	cd backend && source venv/bin/activate && pip install -r requirements.txt
	@echo "✅ Backend dependencies installed"

install-frontend: ## Install Node.js frontend dependencies
	@echo "Installing frontend dependencies..."
	cd frontend && npm install
	@echo "✅ Frontend dependencies installed"

# Testing targets
test: test-backend test-frontend ## Run all tests

test-backend: ## Run backend tests
	@echo "Running backend tests..."
	cd backend && source venv/bin/activate && python3 -m pytest tests/ -v --tb=short
	@echo "✅ Backend tests completed"

test-backend-coverage: ## Run backend tests with coverage
	@echo "Running backend tests with coverage..."
	cd backend && source venv/bin/activate && python3 -m pytest tests/ --cov=backend --cov-report=html --cov-report=term-missing -v
	@echo "✅ Coverage report generated at backend/htmlcov/index.html"

test-frontend: ## Run frontend tests
	@echo "Running frontend tests..."
	cd frontend && npm test -- --watchAll=false --coverage --silent
	@echo "✅ Frontend tests completed"

test-frontend-watch: ## Run frontend tests in watch mode
	@echo "Watching frontend tests..."
	cd frontend && npm test

test-tdd: ## Run tests in TDD mode (showing failures for unimplemented features)
	@echo "🔴 Running TDD Tests (expecting failures)..."
	@echo ""
	@echo "Backend Tests:"
	-cd backend && source venv/bin/activate && python3 -m pytest tests/ -v --tb=line || echo "✅ Backend tests failing as expected"
	@echo ""
	@echo "Frontend Tests:"
	-cd frontend && npm test -- --watchAll=false --silent || echo "✅ Frontend tests failing as expected"
	@echo ""
	@echo "🎯 This is expected in TDD - implement features to make tests pass!"

test-watch: ## Run backend tests in watch mode
	@echo "Watching backend tests..."
	cd backend && source venv/bin/activate && python3 -m pytest tests/ -v --tb=short -f

# Linting and formatting
lint: lint-backend lint-frontend ## Run all linting

lint-backend: ## Lint Python backend code
	@echo "🔍 Linting backend code..."
	cd backend && source venv/bin/activate && python3 -m flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
	cd backend && source venv/bin/activate && python3 -m mypy .

lint-frontend: ## Lint React frontend code
	@echo "🔍 Linting frontend code..."
	cd frontend && npm run lint 2>/dev/null || echo "⚠️  ESLint not configured yet"

format: format-backend ## Format all code

format-backend: ## Format Python backend code
	@echo "🎨 Formatting backend code..."
	cd backend && source venv/bin/activate && python3 -m black .
	cd backend && source venv/bin/activate && python3 -m isort .

# Development targets
dev: ## Run development servers concurrently
	@echo "Starting development servers..."
	@echo "Backend: http://localhost:8000"
	@echo "Frontend: http://localhost:3000"
	make -j2 dev-backend dev-frontend

dev-backend: ## Run FastAPI development server
	@echo "Starting FastAPI development server..."
	cd backend && source venv/bin/activate && uvicorn main:app --reload --host 0.0.0.0 --port 8000

dev-frontend: ## Run React development server
	@echo "Starting React development server..."
	cd frontend && npm start

# Utility targets
clean: ## Clean build artifacts and dependencies
	@echo "🧹 Cleaning build artifacts..."
	rm -rf backend/venv/
	rm -rf backend/__pycache__/
	rm -rf backend/.pytest_cache/
	rm -rf backend/htmlcov/
	rm -rf backend/.coverage
	rm -rf backend/.mypy_cache/
	rm -rf frontend/node_modules/
	rm -rf frontend/build/
	rm -rf frontend/coverage/
	@echo "✅ Cleanup completed"

setup-git: ## Initialize git hooks and setup
	@echo "Setting up git repository..."
	git init 2>/dev/null || echo "Git already initialized"
	@echo "✅ Git setup completed"

# Project information
info: ## Show project information
	@echo "📊 RewardOps Analytics POC - Project Information"
	@echo "=============================================="
	@echo "Project: Admin Analytics Dashboard with AI"
	@echo "Backend: FastAPI with ReAct Agent + MCP"
	@echo "Frontend: React with Chart.js + WebSocket"
	@echo "Testing: pytest + React Testing Library"
	@echo ""
	@echo "📁 Project Structure:"
	@tree -I 'node_modules|venv|__pycache__|.git' -L 3 2>/dev/null || find . -type d -name "node_modules" -prune -o -name "venv" -prune -o -name "__pycache__" -prune -o -name ".git" -prune -o -type d -print | head -20
	@echo ""
	@echo "🧪 Test Coverage:"
	@echo "Backend tests: $$(cd backend && source venv/bin/activate && python3 -m pytest tests/ --collect-only -q 2>/dev/null | grep -c 'test_' || echo '0') test cases"
	@echo "Frontend tests: $$(cd frontend && find src/__tests__ -name "*.test.js" -exec grep -l "test\\|it" {} \\; 2>/dev/null | wc -l || echo '0') test files"

# Documentation
docs: ## Generate project documentation
	@echo "📚 Generating documentation..."
	@echo "See README.md for complete setup and usage instructions"
	@echo "Test documentation available in:"
	@echo "  - backend/tests/test_main.py"
	@echo "  - backend/tests/test_react_agent.py" 
	@echo "  - frontend/src/__tests__/"
	@echo "✅ Documentation links provided"

# Docker targets
docker-build: ## Build Docker images
	@echo "🐳 Building Docker images..."
	docker-compose build --no-cache
	@echo "✅ Docker images built successfully"

docker-up: ## Start services with Docker Compose
	@echo "🚀 Starting Docker services..."
	docker-compose up -d
	@echo "✅ Services started. Frontend: http://localhost:3000, Backend: http://localhost:8000"

docker-dev: ## Start development environment with Docker
	@echo "🛠️ Starting development environment..."
	docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d
	@echo "✅ Development environment started with hot reload"

docker-dev-tools: ## Start development environment with tools (pgAdmin, Redis Commander)
	@echo "🛠️ Starting development environment with tools..."
	docker-compose -f docker-compose.yml -f docker-compose.dev.yml --profile dev-tools up -d
	@echo "✅ Development tools started:"
	@echo "  - pgAdmin: http://localhost:8080"
	@echo "  - Redis Commander: http://localhost:8081"

docker-down: ## Stop Docker services
	@echo "🛑 Stopping Docker services..."
	docker-compose down
	@echo "✅ Services stopped"

docker-down-clean: ## Stop Docker services and remove volumes
	@echo "🧹 Stopping services and cleaning volumes..."
	docker-compose down -v --remove-orphans
	@echo "✅ Services stopped and volumes cleaned"

docker-logs: ## View Docker service logs
	@echo "📋 Viewing service logs..."
	docker-compose logs -f

docker-status: ## Check Docker service status
	@echo "📊 Docker service status:"
	docker-compose ps

docker-shell-backend: ## Access backend container shell
	@echo "🐚 Accessing backend container..."
	docker-compose exec backend bash

docker-shell-db: ## Access database container shell
	@echo "🐚 Accessing database container..."
	docker-compose exec database psql -U rewardops_user -d rewardops_analytics

docker-restart: ## Restart Docker services
	@echo "🔄 Restarting Docker services..."
	docker-compose restart
	@echo "✅ Services restarted"
