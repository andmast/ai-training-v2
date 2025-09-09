# Deployment Guide

## Development Environment Setup

### Prerequisites
- Python 3.9+
- Node.js 18+
- PostgreSQL 13+
- Docker & Docker Compose
- MCP Toolbox binary

### Local Development

#### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Setup
```bash
cd frontend
npm install
npm start  # Runs on http://localhost:3000
```

#### Database Setup
```bash
# Start PostgreSQL (already configured with ro-pangea-ai user)
psql -h localhost -U ro-pangea-ai -d pangea_development
```

### Docker Development
```bash
# Start all services
docker-compose -f docker-compose.dev.yml up --build

# Backend: http://localhost:8000
# Frontend: http://localhost:3000
# WebSocket: ws://localhost:8000/ws
```

## Production Deployment

### Environment Variables
```bash
# Backend (.env)
DATABASE_URL=postgresql://user:password@db:5432/pangea_development
OPENAI_API_KEY=your_openai_api_key
MCP_TOOLBOX_PATH=/app/toolbox
REDIS_URL=redis://redis:6379/0
LOG_LEVEL=INFO
CORS_ORIGINS=["https://your-frontend-domain.com"]

# Frontend (.env.production)
REACT_APP_API_URL=https://your-backend-domain.com
REACT_APP_WS_URL=wss://your-backend-domain.com/ws
```

### Docker Production
```bash
docker-compose up -d --build
```

## Testing Strategy

### Unit Tests
```bash
# Backend
cd backend && python -m pytest tests/ -v

# Frontend  
cd frontend && npm test
```

### Integration Tests
```bash
# Test MCP connection
python -m pytest tests/test_mcp_client.py -v

# Test WebSocket flow
python -m pytest tests/test_websocket.py -v
```

### End-to-End Tests
```bash
# Full system test
npm run test:e2e
```
