#!/bin/bash

# RewardOps Analytics POC - Setup and Run Script
# This script installs dependencies and runs tests for both backend and frontend

set -e  # Exit on any error

echo "🚀 RewardOps Analytics POC - Setup & Test Runner"
echo "================================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if we're in the right directory
if [[ ! -f "Makefile" ]]; then
    print_error "Please run this script from the project root directory"
    exit 1
fi

# Parse command line arguments
COMMAND=${1:-"setup"}

case $COMMAND in
    "setup"|"install")
        print_status "Installing all dependencies..."
        
        # Install backend dependencies
        print_status "Setting up Python backend..."
        if command -v python3 &> /dev/null; then
            make install-backend
            print_success "Backend dependencies installed"
        else
            print_error "Python 3 is required but not installed"
            exit 1
        fi
        
        # Install frontend dependencies
        print_status "Setting up React frontend..."
        if command -v npm &> /dev/null; then
            make install-frontend
            print_success "Frontend dependencies installed"
        else
            print_error "npm is required but not installed"
            exit 1
        fi
        
        print_success "All dependencies installed successfully!"
        ;;
        
    "test"|"test-all")
        print_status "Running all tests..."
        
        print_status "Running backend tests..."
        if make test-backend; then
            print_success "Backend tests completed"
        else
            print_warning "Backend tests failed (expected in TDD mode)"
        fi
        
        print_status "Running frontend tests..."
        if make test-frontend; then
            print_success "Frontend tests completed"
        else
            print_warning "Frontend tests failed (expected in TDD mode)"
        fi
        ;;
        
    "test-tdd")
        print_status "Running TDD tests (expecting failures)..."
        make test-tdd
        ;;
        
    "test-backend")
        print_status "Running backend tests only..."
        make test-backend
        ;;
        
    "test-frontend")
        print_status "Running frontend tests only..."
        make test-frontend
        ;;
        
    "dev"|"start")
        print_status "Starting development servers..."
        print_warning "This will start both backend and frontend servers"
        print_warning "Backend: http://localhost:8000"
        print_warning "Frontend: http://localhost:3000"
        make dev
        ;;
        
    "dev-backend")
        print_status "Starting backend development server..."
        print_warning "Backend will be available at: http://localhost:8000"
        make dev-backend
        ;;
        
    "dev-frontend")
        print_status "Starting frontend development server..."
        print_warning "Frontend will be available at: http://localhost:3000"
        make dev-frontend
        ;;
        
    "clean")
        print_status "Cleaning build artifacts..."
        make clean
        print_success "Cleanup completed"
        ;;
        
    "lint")
        print_status "Running code linting..."
        make lint
        ;;
        
    "format")
        print_status "Formatting code..."
        make format
        ;;
        
    "health")
        print_status "Checking system health..."
        
        # Check Python
        if command -v python3 &> /dev/null; then
            PYTHON_VERSION=$(python3 --version)
            print_success "Python: $PYTHON_VERSION"
        else
            print_error "Python 3 not found"
        fi
        
        # Check Node.js
        if command -v node &> /dev/null; then
            NODE_VERSION=$(node --version)
            print_success "Node.js: $NODE_VERSION"
        else
            print_error "Node.js not found"
        fi
        
        # Check npm
        if command -v npm &> /dev/null; then
            NPM_VERSION=$(npm --version)
            print_success "npm: $NPM_VERSION"
        else
            print_error "npm not found"
        fi
        
        # Check make
        if command -v make &> /dev/null; then
            print_success "make: Available"
        else
            print_error "make not found"
        fi
        
        # Check project structure
        if [[ -d "backend" && -d "frontend" ]]; then
            print_success "Project structure: Valid"
        else
            print_error "Invalid project structure"
        fi
        ;;
        
    "help"|"-h"|"--help")
        echo ""
        echo "Usage: $0 [COMMAND]"
        echo ""
        echo "Commands:"
        echo "  setup, install    Install all dependencies"
        echo "  test, test-all    Run all tests"
        echo "  test-tdd          Run tests in TDD mode (expecting failures)"
        echo "  test-backend      Run backend tests only"
        echo "  test-frontend     Run frontend tests only"
        echo "  dev, start        Start both development servers"
        echo "  dev-backend       Start backend development server"
        echo "  dev-frontend      Start frontend development server"
        echo "  clean             Clean build artifacts"
        echo "  lint              Run code linting"
        echo "  format            Format code"
        echo "  health            Check system requirements"
        echo "  help              Show this help message"
        echo ""
        echo "Examples:"
        echo "  $0 setup          # Install all dependencies"
        echo "  $0 test-tdd       # Run TDD tests"
        echo "  $0 dev            # Start development servers"
        echo ""
        ;;
        
    *)
        print_error "Unknown command: $COMMAND"
        print_warning "Use '$0 help' to see available commands"
        exit 1
        ;;
esac

print_success "Script completed successfully!"
