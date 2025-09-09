# Natural Language Analytics POC - Comprehensive Architectural Plan

## 1. System Overview

### Business Objective
Build a POC that allows business users to ask natural language questions about e-commerce data and receive interactive visualizations through a React frontend, FastAPI backend with WebSocket communication, orchestrating MCP Toolbox for database access and LLM-sandbox for UI generation.

### High-Level Architecture
```
[User] → [React Frontend] ↔ [WebSocket] ↔ [FastAPI Backend] → [ReAct Agent] → [MCP Tools]
                                                                    ↓
                                                               [OpenAI API]
                                                                    ↓
                                                              [UI Components]
```

## 2. Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant React as React Frontend
    participant WS as WebSocket Connection
    participant API as FastAPI Backend
    participant Agent as ReAct Agent
    participant MCP as MCP Toolbox
    participant LLM as OpenAI API
    participant DB as PostgreSQL

    User->>React: Types natural language query
    React->>WS: Send query message
    WS->>API: Forward query
    
    API->>Agent: Initialize ReAct reasoning
    Agent->>API: STATUS_UPDATE: "Analyzing query..."
    API->>WS: Forward status
    WS->>React: Display status
    
    Agent->>MCP: Request schema information
    MCP->>DB: Execute schema queries
    DB->>MCP: Return table structure
    MCP->>Agent: Schema data
    
    Agent->>API: STATUS_UPDATE: "Generating SQL..."
    API->>WS: Forward status
    WS->>React: Update status
    
    Agent->>LLM: Generate SQL from natural language
    LLM->>Agent: Return SQL query
    
    Agent->>MCP: Execute generated SQL
    MCP->>DB: Execute query
    DB->>MCP: Return results
    MCP->>Agent: Query results
    
    Agent->>API: STATUS_UPDATE: "Creating visualization..."
    API->>WS: Forward status
    WS->>React: Update status
    
    Agent->>LLM: Generate Chart.js configuration
    LLM->>Agent: Return chart config
    
    Agent->>API: SUCCESS: Complete response
    API->>WS: Forward success
    WS->>React: Render chart and data
    React->>User: Display interactive visualization
    
    Note over User,DB: Error Handling Flow
    alt SQL Error
        MCP->>Agent: SQL execution error
        Agent->>LLM: Refine query based on error
        Agent->>API: STATUS_UPDATE: "Refining query..."
        API->>WS: Forward status
        WS->>React: Show retry status
    end
    
    alt Critical Error
        Agent->>API: ERROR: Detailed error message
        API->>WS: Forward error
        WS->>React: Display error UI
        React->>User: Show error with retry option
    end
```

## 3. Detailed File Structure

```
ai-training-v2/
├── .github/
│   └── copilot-instructions.md
├── .vscode/
│   └── mcp.json
├── config/
│   └── tools.yaml
├── docs/
│   ├── ARCHITECTURAL_PLAN.md
│   ├── API_DOCUMENTATION.md
│   └── DEPLOYMENT_GUIDE.md
├── backend/
│   ├── __init__.py
│   ├── main.py                          # FastAPI app entry point
│   ├── api/
│   │   ├── __init__.py
│   │   ├── websocket.py                 # WebSocket handlers
│   │   ├── health.py                    # Health check endpoints
│   │   └── models/
│   │       ├── __init__.py
│   │       ├── websocket_models.py      # WebSocket message schemas
│   │       └── response_models.py       # API response schemas
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py                    # Configuration management
│   │   ├── exceptions.py                # Custom exceptions
│   │   └── logging.py                   # Logging configuration
│   ├── services/
│   │   ├── __init__.py
│   │   ├── react_agent.py               # ReAct reasoning implementation
│   │   ├── mcp_client.py                # MCP Toolbox integration
│   │   ├── llm_service.py               # OpenAI API service
│   │   ├── query_generator.py           # SQL generation logic
│   │   ├── chart_generator.py           # Chart.js config generation
│   │   └── validation.py                # Input validation
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── sql_safety.py                # SQL injection prevention
│   │   ├── error_handler.py             # Error handling utilities
│   │   └── cache.py                     # Caching utilities
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py                  # Test configuration
│   │   ├── test_websocket.py            # WebSocket tests
│   │   ├── test_react_agent.py          # Agent tests
│   │   ├── test_mcp_client.py           # MCP integration tests
│   │   └── test_query_generation.py     # Query generation tests
│   └── requirements.txt
├── frontend/
│   ├── public/
│   │   ├── index.html
│   │   └── favicon.ico
│   ├── src/
│   │   ├── components/
│   │   │   ├── Chat/
│   │   │   │   ├── ChatInterface.tsx    # Main chat component
│   │   │   │   ├── MessageList.tsx      # Message display
│   │   │   │   ├── QueryInput.tsx       # Input component
│   │   │   │   └── StatusIndicator.tsx  # Status display
│   │   │   ├── Visualization/
│   │   │   │   ├── ChartRenderer.tsx    # Chart.js wrapper
│   │   │   │   ├── DataTable.tsx        # Data table display
│   │   │   │   └── ExportButton.tsx     # Data export functionality
│   │   │   ├── Layout/
│   │   │   │   ├── Header.tsx           # App header
│   │   │   │   ├── Sidebar.tsx          # Navigation sidebar
│   │   │   │   └── Footer.tsx           # App footer
│   │   │   └── Common/
│   │   │       ├── LoadingSpinner.tsx   # Loading states
│   │   │       ├── ErrorBoundary.tsx    # Error handling
│   │   │       └── Toast.tsx            # Notifications
│   │   ├── hooks/
│   │   │   ├── useWebSocket.ts          # WebSocket connection hook
│   │   │   ├── useChat.ts               # Chat state management
│   │   │   └── useVisualization.ts      # Chart state management
│   │   ├── services/
│   │   │   ├── websocket.ts             # WebSocket client
│   │   │   ├── api.ts                   # HTTP API client
│   │   │   └── storage.ts               # Local storage utilities
│   │   ├── types/
│   │   │   ├── websocket.ts             # WebSocket message types
│   │   │   ├── chart.ts                 # Chart configuration types
│   │   │   └── api.ts                   # API response types
│   │   ├── utils/
│   │   │   ├── formatters.ts            # Data formatting utilities
│   │   │   ├── validators.ts            # Input validation
│   │   │   └── constants.ts             # Application constants
│   │   ├── styles/
│   │   │   ├── globals.css              # Global styles
│   │   │   └── components.css           # Component styles
│   │   ├── App.tsx                      # Main App component
│   │   ├── index.tsx                    # React entry point
│   │   └── setupTests.ts                # Test setup
│   ├── package.json
│   ├── tsconfig.json
│   └── jest.config.js
├── database/
│   ├── sample_schema.sql                # Sample data (if needed)
│   └── migrations/                      # Database migrations
├── .env.example                         # Environment template
├── .gitignore
├── docker-compose.yml
├── docker-compose.dev.yml
├── README.md
├── toolbox                              # MCP Toolbox binary
└── pytest.ini                          # Python test configuration
```

## 4. WebSocket API Contract

### Message Format
All messages follow this base structure:
```typescript
interface BaseMessage {
  id: string;                    // Unique message identifier
  timestamp: string;             // ISO 8601 timestamp
  type: MessageType;             // Message type enum
  sessionId: string;             // WebSocket session identifier
}
```

### Message Types

#### 4.1 SUCCESS Messages
```typescript
interface SuccessMessage extends BaseMessage {
  type: 'SUCCESS';
  data: {
    query: string;               // Original user query
    sql: string;                 // Generated SQL query
    results: any[];              // Query results
    chartConfig: ChartConfig;    // Chart.js configuration
    metadata: {
      executionTime: number;     // Query execution time (ms)
      rowCount: number;          // Number of rows returned
      dataSource: string;        // Source table(s)
    };
  };
}

interface ChartConfig {
  type: 'bar' | 'line' | 'pie' | 'doughnut' | 'scatter';
  data: {
    labels: string[];
    datasets: {
      label: string;
      data: number[];
      backgroundColor?: string | string[];
      borderColor?: string | string[];
      borderWidth?: number;
    }[];
  };
  options: {
    responsive: boolean;
    plugins?: {
      title?: { display: boolean; text: string; };
      legend?: { display: boolean; position: string; };
    };
    scales?: any;
  };
}
```

#### 4.2 ERROR Messages
```typescript
interface ErrorMessage extends BaseMessage {
  type: 'ERROR';
  error: {
    code: ErrorCode;             // Standardized error code
    message: string;             // Human-readable error message
    details?: string;            // Technical details for debugging
    recoverable: boolean;        // Whether user can retry
    suggestions?: string[];      // Suggested fixes or alternatives
  };
}

enum ErrorCode {
  INVALID_QUERY = 'INVALID_QUERY',
  SQL_GENERATION_FAILED = 'SQL_GENERATION_FAILED',
  DATABASE_ERROR = 'DATABASE_ERROR',
  CHART_GENERATION_FAILED = 'CHART_GENERATION_FAILED',
  RATE_LIMIT_EXCEEDED = 'RATE_LIMIT_EXCEEDED',
  AUTHENTICATION_FAILED = 'AUTHENTICATION_FAILED',
  INTERNAL_SERVER_ERROR = 'INTERNAL_SERVER_ERROR',
  TIMEOUT_ERROR = 'TIMEOUT_ERROR',
  VALIDATION_ERROR = 'VALIDATION_ERROR'
}
```

#### 4.3 STATUS_UPDATE Messages
```typescript
interface StatusUpdateMessage extends BaseMessage {
  type: 'STATUS_UPDATE';
  status: {
    stage: ProcessingStage;      // Current processing stage
    message: string;             // Status description
    progress?: number;           // Progress percentage (0-100)
    estimatedTimeRemaining?: number; // Estimated time in ms
  };
}

enum ProcessingStage {
  RECEIVED = 'RECEIVED',
  ANALYZING_QUERY = 'ANALYZING_QUERY',
  FETCHING_SCHEMA = 'FETCHING_SCHEMA',
  GENERATING_SQL = 'GENERATING_SQL',
  EXECUTING_QUERY = 'EXECUTING_QUERY',
  GENERATING_VISUALIZATION = 'GENERATING_VISUALIZATION',
  FINALIZING = 'FINALIZING'
}
```

### Client-to-Server Messages

#### Query Request
```typescript
interface QueryRequest extends BaseMessage {
  type: 'QUERY_REQUEST';
  query: string;                 // Natural language query
  preferences?: {
    chartType?: string;          // Preferred chart type
    maxRows?: number;            // Maximum rows to return
    timeout?: number;            // Request timeout in ms
  };
}
```

#### Connection Management
```typescript
interface ConnectionRequest extends BaseMessage {
  type: 'CONNECT' | 'DISCONNECT' | 'PING';
  clientInfo?: {
    userAgent: string;
    version: string;
  };
}
```

## 5. API Endpoint Documentation

### WebSocket Endpoints
- `ws://localhost:8000/ws` - Main WebSocket connection for real-time communication

### HTTP Endpoints
- `GET /health` - Health check endpoint
- `GET /api/schema` - Get database schema information
- `POST /api/validate-query` - Validate natural language query
- `GET /api/metrics` - System performance metrics

## 6. Technology Stack Details

### Backend (FastAPI)
- **FastAPI**: ASGI framework with automatic OpenAPI docs
- **WebSockets**: Real-time bidirectional communication
- **Pydantic**: Data validation and serialization
- **asyncio**: Asynchronous programming support
- **python-multipart**: File upload support

### Frontend (React + TypeScript)
- **React 18**: Modern React with concurrent features
- **TypeScript**: Type-safe JavaScript development
- **Chart.js**: Canvas-based charts with React integration
- **TailwindCSS**: Utility-first CSS framework
- **React Query**: Server state management and caching

### Integration Layer
- **MCP Toolbox**: Standardized database tool integration
- **OpenAI API**: GPT-4 for natural language processing
- **PostgreSQL**: Primary data source (pangea_development)

## 7. Security Considerations

### SQL Injection Prevention
- Parameterized queries only
- SQL query validation before execution
- Whitelist of allowed SQL operations (SELECT only)
- Query complexity limits

### Authentication & Authorization
- WebSocket connection authentication
- Rate limiting per session
- Query audit logging
- Sensitive data filtering

### Data Protection
- No PII exposure in logs
- Query result size limits
- Timeout protections
- Error message sanitization

## 8. Error Handling Strategy

### Three-Tier Error Handling
1. **Client-Side**: Input validation, connection management
2. **Server-Side**: Business logic errors, graceful degradation
3. **Integration**: MCP/API failures, retry mechanisms

### Error Recovery Patterns
- Automatic retry with exponential backoff
- Fallback to simplified queries
- Graceful degradation of visualization features
- User-friendly error messages with actionable guidance

## 9. Performance Considerations

### Optimization Strategies
- Query result caching (Redis optional)
- Database connection pooling
- Asynchronous processing for long-running queries
- Progressive data loading for large datasets

### Monitoring & Metrics
- Query execution time tracking
- WebSocket connection health
- Error rate monitoring
- User interaction analytics

## 10. Development Workflow

### Test-Driven Development
1. Write failing tests for new features
2. Implement minimal functionality to pass tests
3. Refactor and optimize
4. Integration testing with MCP tools

### CI/CD Pipeline
- Automated testing on push
- Code quality checks (linting, type checking)
- Docker container building
- Deployment to staging environment

This architectural plan provides a robust foundation for building a production-ready natural language analytics system with proper error handling, real-time communication, and extensible design patterns.
