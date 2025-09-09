# WebSocket API Contract Documentation

## Message Flow Architecture

### Connection Lifecycle
```
1. Client connects to ws://localhost:8000/ws
2. Server sends CONNECTION_ESTABLISHED status
3. Client sends QUERY_REQUEST messages
4. Server responds with STATUS_UPDATE → SUCCESS/ERROR flow
5. Client can send DISCONNECT or connection times out
```

### Message Validation Schema

#### Base Message Validation
```python
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Union, Optional, Dict, Any
from enum import Enum

class MessageType(str, Enum):
    # Client to Server
    QUERY_REQUEST = "QUERY_REQUEST"
    CONNECT = "CONNECT"
    DISCONNECT = "DISCONNECT"
    PING = "PING"
    
    # Server to Client
    SUCCESS = "SUCCESS"
    ERROR = "ERROR"
    STATUS_UPDATE = "STATUS_UPDATE"
    CONNECTION_ESTABLISHED = "CONNECTION_ESTABLISHED"
    PONG = "PONG"

class BaseWebSocketMessage(BaseModel):
    id: str = Field(..., description="Unique message identifier")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    type: MessageType
    sessionId: str = Field(..., description="WebSocket session identifier")
```

### Detailed Message Schemas

#### 1. Query Request (Client → Server)
```python
class QueryPreferences(BaseModel):
    chartType: Optional[str] = Field(None, description="Preferred chart type")
    maxRows: Optional[int] = Field(1000, ge=1, le=10000, description="Maximum rows")
    timeout: Optional[int] = Field(30000, ge=1000, le=120000, description="Timeout in ms")
    includeRawData: Optional[bool] = Field(True, description="Include raw data in response")

class QueryRequestMessage(BaseWebSocketMessage):
    type: MessageType = MessageType.QUERY_REQUEST
    query: str = Field(..., min_length=3, max_length=500, description="Natural language query")
    preferences: Optional[QueryPreferences] = None
    
    class Config:
        schema_extra = {
            "example": {
                "id": "msg_12345",
                "timestamp": "2025-09-05T16:30:00Z",
                "type": "QUERY_REQUEST",
                "sessionId": "session_abcde",
                "query": "Show me the top 10 products by revenue this month",
                "preferences": {
                    "chartType": "bar",
                    "maxRows": 100,
                    "timeout": 15000
                }
            }
        }
```

#### 2. Status Updates (Server → Client)
```python
class ProcessingStage(str, Enum):
    RECEIVED = "RECEIVED"
    ANALYZING_QUERY = "ANALYZING_QUERY"
    FETCHING_SCHEMA = "FETCHING_SCHEMA"
    GENERATING_SQL = "GENERATING_SQL"
    VALIDATING_SQL = "VALIDATING_SQL"
    EXECUTING_QUERY = "EXECUTING_QUERY"
    PROCESSING_RESULTS = "PROCESSING_RESULTS"
    GENERATING_VISUALIZATION = "GENERATING_VISUALIZATION"
    FINALIZING = "FINALIZING"

class StatusData(BaseModel):
    stage: ProcessingStage
    message: str = Field(..., description="Human-readable status message")
    progress: Optional[int] = Field(None, ge=0, le=100, description="Progress percentage")
    estimatedTimeRemaining: Optional[int] = Field(None, description="Estimated time in ms")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional stage-specific data")

class StatusUpdateMessage(BaseWebSocketMessage):
    type: MessageType = MessageType.STATUS_UPDATE
    status: StatusData
    
    class Config:
        schema_extra = {
            "example": {
                "id": "msg_12346",
                "timestamp": "2025-09-05T16:30:05Z",
                "type": "STATUS_UPDATE",
                "sessionId": "session_abcde",
                "status": {
                    "stage": "GENERATING_SQL",
                    "message": "Converting your query to SQL...",
                    "progress": 45,
                    "estimatedTimeRemaining": 3000,
                    "details": {
                        "tablesIdentified": ["orders", "order_items"],
                        "complexity": "medium"
                    }
                }
            }
        }
```

#### 3. Success Response (Server → Client)
```python
class ChartDataset(BaseModel):
    label: str
    data: List[Union[int, float]]
    backgroundColor: Optional[Union[str, List[str]]] = None
    borderColor: Optional[Union[str, List[str]]] = None
    borderWidth: Optional[int] = 1

class ChartData(BaseModel):
    labels: List[str]
    datasets: List[ChartDataset]

class ChartOptions(BaseModel):
    responsive: bool = True
    maintainAspectRatio: bool = False
    plugins: Optional[Dict[str, Any]] = None
    scales: Optional[Dict[str, Any]] = None

class ChartConfig(BaseModel):
    type: str = Field(..., regex="^(bar|line|pie|doughnut|scatter|radar|polarArea)$")
    data: ChartData
    options: ChartOptions

class QueryMetadata(BaseModel):
    executionTime: int = Field(..., description="Query execution time in milliseconds")
    rowCount: int = Field(..., description="Number of rows returned")
    dataSource: List[str] = Field(..., description="Source tables used")
    sqlQuery: str = Field(..., description="Generated SQL query")
    queryComplexity: str = Field(..., regex="^(low|medium|high)$")
    cacheHit: bool = Field(False, description="Whether result was cached")

class SuccessData(BaseModel):
    query: str = Field(..., description="Original user query")
    results: List[Dict[str, Any]] = Field(..., description="Query results")
    chartConfig: ChartConfig
    metadata: QueryMetadata
    insights: Optional[List[str]] = Field(None, description="AI-generated insights")

class SuccessMessage(BaseWebSocketMessage):
    type: MessageType = MessageType.SUCCESS
    data: SuccessData
    
    class Config:
        schema_extra = {
            "example": {
                "id": "msg_12347",
                "timestamp": "2025-09-05T16:30:10Z",
                "type": "SUCCESS",
                "sessionId": "session_abcde",
                "data": {
                    "query": "Show me the top 10 products by revenue this month",
                    "results": [
                        {"product_name": "Widget A", "revenue": 15000},
                        {"product_name": "Widget B", "revenue": 12000}
                    ],
                    "chartConfig": {
                        "type": "bar",
                        "data": {
                            "labels": ["Widget A", "Widget B"],
                            "datasets": [{
                                "label": "Revenue",
                                "data": [15000, 12000],
                                "backgroundColor": ["#3B82F6", "#10B981"]
                            }]
                        },
                        "options": {
                            "responsive": True,
                            "plugins": {
                                "title": {
                                    "display": True,
                                    "text": "Top 10 Products by Revenue"
                                }
                            }
                        }
                    },
                    "metadata": {
                        "executionTime": 1250,
                        "rowCount": 10,
                        "dataSource": ["orders", "order_items", "items"],
                        "sqlQuery": "SELECT i.name as product_name, SUM(oi.total) as revenue FROM orders o JOIN order_items oi ON o.id = oi.order_id JOIN items i ON oi.item_id = i.id WHERE o.created_at >= date_trunc('month', NOW()) GROUP BY i.name ORDER BY revenue DESC LIMIT 10",
                        "queryComplexity": "medium",
                        "cacheHit": false
                    },
                    "insights": [
                        "Widget A shows 25% higher revenue than Widget B",
                        "These products represent 45% of total monthly revenue"
                    ]
                }
            }
        }
```

#### 4. Error Response (Server → Client)
```python
class ErrorCode(str, Enum):
    # Client Errors (4xx equivalent)
    INVALID_QUERY = "INVALID_QUERY"
    QUERY_TOO_COMPLEX = "QUERY_TOO_COMPLEX"
    RATE_LIMIT_EXCEEDED = "RATE_LIMIT_EXCEEDED"
    AUTHENTICATION_FAILED = "AUTHENTICATION_FAILED"
    VALIDATION_ERROR = "VALIDATION_ERROR"
    UNSUPPORTED_OPERATION = "UNSUPPORTED_OPERATION"
    
    # Server Errors (5xx equivalent)
    SQL_GENERATION_FAILED = "SQL_GENERATION_FAILED"
    DATABASE_ERROR = "DATABASE_ERROR"
    CHART_GENERATION_FAILED = "CHART_GENERATION_FAILED"
    INTERNAL_SERVER_ERROR = "INTERNAL_SERVER_ERROR"
    TIMEOUT_ERROR = "TIMEOUT_ERROR"
    MCP_CONNECTION_ERROR = "MCP_CONNECTION_ERROR"
    LLM_SERVICE_ERROR = "LLM_SERVICE_ERROR"

class ErrorDetails(BaseModel):
    code: ErrorCode
    message: str = Field(..., description="Human-readable error message")
    details: Optional[str] = Field(None, description="Technical details for debugging")
    recoverable: bool = Field(..., description="Whether user can retry")
    suggestions: Optional[List[str]] = Field(None, description="Suggested fixes")
    retryAfter: Optional[int] = Field(None, description="Seconds to wait before retry")
    documentationUrl: Optional[str] = Field(None, description="Link to relevant docs")

class ErrorMessage(BaseWebSocketMessage):
    type: MessageType = MessageType.ERROR
    error: ErrorDetails
    
    class Config:
        schema_extra = {
            "example": {
                "id": "msg_12348",
                "timestamp": "2025-09-05T16:30:08Z",
                "type": "ERROR",
                "sessionId": "session_abcde",
                "error": {
                    "code": "SQL_GENERATION_FAILED",
                    "message": "Could not generate SQL query from your request",
                    "details": "The query contains ambiguous table references that cannot be resolved automatically",
                    "recoverable": True,
                    "suggestions": [
                        "Try being more specific about which data you want to see",
                        "Use table names like 'orders' or 'products' in your query",
                        "Check the available data sources in the schema panel"
                    ],
                    "retryAfter": 0,
                    "documentationUrl": "https://docs.example.com/query-tips"
                }
            }
        }
```

## Edge Cases and Error Scenarios

### 1. Connection Edge Cases
```python
# Connection timeout
class ConnectionTimeoutError(BaseModel):
    code: ErrorCode = ErrorCode.TIMEOUT_ERROR
    message: str = "Connection timed out after 30 seconds"
    recoverable: bool = True
    suggestions: List[str] = ["Check your internet connection", "Try refreshing the page"]

# Rate limiting
class RateLimitError(BaseModel):
    code: ErrorCode = ErrorCode.RATE_LIMIT_EXCEEDED
    message: str = "Too many requests. Please wait before sending another query."
    recoverable: bool = True
    retryAfter: int = 60  # seconds
```

### 2. Query Processing Edge Cases
```python
# Complex query handling
class ComplexQueryError(BaseModel):
    code: ErrorCode = ErrorCode.QUERY_TOO_COMPLEX
    message: str = "Query is too complex and may impact system performance"
    suggestions: List[str] = [
        "Try breaking down your query into smaller parts",
        "Reduce the time range or number of conditions",
        "Contact support for assistance with complex analytics"
    ]

# Ambiguous query
class AmbiguousQueryError(BaseModel):
    code: ErrorCode = ErrorCode.INVALID_QUERY
    message: str = "Query is ambiguous and could have multiple interpretations"
    suggestions: List[str] = [
        "Be more specific about the time period",
        "Clarify which metrics you want to see",
        "Use specific table or column names"
    ]
```

### 3. Data Processing Edge Cases
```python
# Large result set
class LargeResultSetWarning(BaseModel):
    stage: ProcessingStage = ProcessingStage.PROCESSING_RESULTS
    message: str = "Large result set detected. Processing may take longer."
    progress: int = 75
    details: Dict[str, Any] = {
        "estimatedRows": 50000,
        "processingChunks": True,
        "willPaginate": True
    }

# Empty result set
class EmptyResultSetResponse(BaseModel):
    query: str
    results: List[Dict[str, Any]] = []
    chartConfig: Optional[ChartConfig] = None
    metadata: QueryMetadata
    insights: List[str] = ["No data found matching your criteria"]
```

## WebSocket Connection Management

### Connection States
```python
class ConnectionState(str, Enum):
    CONNECTING = "CONNECTING"
    CONNECTED = "CONNECTED"
    PROCESSING = "PROCESSING"
    DISCONNECTING = "DISCONNECTING"
    DISCONNECTED = "DISCONNECTED"
    ERROR = "ERROR"

class ConnectionInfo(BaseModel):
    sessionId: str
    state: ConnectionState
    connectedAt: datetime
    lastActivity: datetime
    queryCount: int = 0
    errorCount: int = 0
```

### Heartbeat and Keep-alive
```python
# Client sends ping every 30 seconds
class PingMessage(BaseWebSocketMessage):
    type: MessageType = MessageType.PING

# Server responds with pong
class PongMessage(BaseWebSocketMessage):
    type: MessageType = MessageType.PONG
    serverTime: datetime = Field(default_factory=datetime.utcnow)
```

This comprehensive API contract ensures robust communication between the frontend and backend, with detailed error handling, validation, and edge case management for a production-ready natural language analytics system.
