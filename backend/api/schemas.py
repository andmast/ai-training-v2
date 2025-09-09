"""
WebSocket API Message Schemas

Following the API Documentation patterns for proper message validation.
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Union, Optional, Dict, Any, List
from enum import Enum


class MessageType(str, Enum):
    """WebSocket message types."""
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


class ProcessingStage(str, Enum):
    """Processing stages for status updates."""
    RECEIVED = "RECEIVED"
    ANALYZING_QUERY = "ANALYZING_QUERY"
    FETCHING_SCHEMA = "FETCHING_SCHEMA"
    GENERATING_SQL = "GENERATING_SQL"
    VALIDATING_SQL = "VALIDATING_SQL"
    EXECUTING_QUERY = "EXECUTING_QUERY"
    PROCESSING_RESULTS = "PROCESSING_RESULTS"
    GENERATING_VISUALIZATION = "GENERATING_VISUALIZATION"
    FINALIZING = "FINALIZING"


class BaseWebSocketMessage(BaseModel):
    """Base WebSocket message structure."""
    id: str = Field(..., description="Unique message identifier")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    type: MessageType
    sessionId: str = Field(..., description="WebSocket session identifier")
    
    def dict(self, **kwargs):
        """Override dict method to properly serialize datetime objects."""
        data = super().dict(**kwargs)
        if isinstance(data.get('timestamp'), datetime):
            data['timestamp'] = data['timestamp'].isoformat()
        return data


class QueryPreferences(BaseModel):
    """Query preferences for customization."""
    chartType: Optional[str] = Field(None, description="Preferred chart type")
    maxRows: Optional[int] = Field(1000, ge=1, le=10000, description="Maximum rows")
    timeout: Optional[int] = Field(30000, ge=1000, le=120000, description="Timeout in ms")
    includeRawData: Optional[bool] = Field(True, description="Include raw data in response")


class QueryRequestMessage(BaseWebSocketMessage):
    """Client query request message."""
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


class StatusData(BaseModel):
    """Status update data."""
    stage: ProcessingStage
    message: str = Field(..., description="Human-readable status message")
    progress: Optional[int] = Field(None, ge=0, le=100, description="Progress percentage")
    estimatedTimeRemaining: Optional[int] = Field(None, description="Estimated time in ms")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional stage-specific data")


class StatusUpdateMessage(BaseWebSocketMessage):
    """Server status update message."""
    type: MessageType = MessageType.STATUS_UPDATE
    status: StatusData


class ChartConfiguration(BaseModel):
    """Chart configuration for visualizations."""
    type: str = Field(..., description="Chart type (bar, line, pie, etc.)")
    data: List[Union[int, float]] = Field(..., description="Chart data values")
    labels: List[str] = Field(..., description="Chart labels")
    title: str = Field(..., description="Chart title")
    currency: bool = Field(False, description="Whether values represent currency")
    options: Optional[Dict[str, Any]] = Field(None, description="Additional chart options")


class QueryResult(BaseModel):
    """Query execution result."""
    data: List[Dict[str, Any]] = Field(..., description="Raw query result data")
    sql: Optional[str] = Field(None, description="Executed SQL query")
    count: int = Field(..., description="Number of result rows")
    executionTime: Optional[float] = Field(None, description="Query execution time in seconds")


class VisualizationData(BaseModel):
    """Visualization data for frontend."""
    chart: Optional[ChartConfiguration] = None
    table: Optional[QueryResult] = None
    insights: Optional[List[str]] = Field(None, description="Key insights from the data")
    summary: Optional[str] = Field(None, description="Summary of findings")


class SuccessResponseData(BaseModel):
    """Success response data."""
    query: str = Field(..., description="Original user query")
    result: QueryResult
    visualization: Optional[VisualizationData] = None
    processingTime: float = Field(..., description="Total processing time in seconds")
    iterations: int = Field(1, description="Number of ReAct iterations")


class SuccessMessage(BaseWebSocketMessage):
    """Server success response message."""
    type: MessageType = MessageType.SUCCESS
    data: SuccessResponseData


class ErrorData(BaseModel):
    """Error response data."""
    message: str = Field(..., description="Error message")
    code: Optional[str] = Field(None, description="Error code")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    query: Optional[str] = Field(None, description="Original query that caused the error")
    suggestion: Optional[str] = Field(None, description="Suggestion for fixing the error")


class ErrorMessage(BaseWebSocketMessage):
    """Server error response message."""
    type: MessageType = MessageType.ERROR
    error: ErrorData


class ConnectionEstablishedMessage(BaseWebSocketMessage):
    """Server connection established message."""
    type: MessageType = MessageType.CONNECTION_ESTABLISHED
    data: Dict[str, Any] = Field(default_factory=dict, description="Connection metadata")


class PingMessage(BaseWebSocketMessage):
    """Client ping message."""
    type: MessageType = MessageType.PING


class PongMessage(BaseWebSocketMessage):
    """Server pong response."""
    type: MessageType = MessageType.PONG


class DisconnectMessage(BaseWebSocketMessage):
    """Client disconnect message."""
    type: MessageType = MessageType.DISCONNECT
    reason: Optional[str] = Field(None, description="Disconnect reason")


# Union type for all possible messages
WebSocketMessage = Union[
    QueryRequestMessage,
    StatusUpdateMessage,
    SuccessMessage,
    ErrorMessage,
    ConnectionEstablishedMessage,
    PingMessage,
    PongMessage,
    DisconnectMessage
]


def create_status_message(
    session_id: str,
    stage: ProcessingStage,
    message: str,
    progress: Optional[int] = None,
    details: Optional[Dict[str, Any]] = None
) -> StatusUpdateMessage:
    """Helper function to create status update messages."""
    import uuid
    
    return StatusUpdateMessage(
        id=f"status_{uuid.uuid4().hex[:8]}",
        sessionId=session_id,
        status=StatusData(
            stage=stage,
            message=message,
            progress=progress,
            details=details
        )
    )


def create_success_message(
    session_id: str,
    query: str,
    result: QueryResult,
    processing_time: float,
    visualization: Optional[VisualizationData] = None,
    iterations: int = 1
) -> SuccessMessage:
    """Helper function to create success response messages."""
    import uuid
    
    return SuccessMessage(
        id=f"success_{uuid.uuid4().hex[:8]}",
        sessionId=session_id,
        data=SuccessResponseData(
            query=query,
            result=result,
            visualization=visualization,
            processingTime=processing_time,
            iterations=iterations
        )
    )


def create_error_message(
    session_id: str,
    message: str,
    code: Optional[str] = None,
    query: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None,
    suggestion: Optional[str] = None
) -> ErrorMessage:
    """Helper function to create error messages."""
    import uuid
    
    return ErrorMessage(
        id=f"error_{uuid.uuid4().hex[:8]}",
        sessionId=session_id,
        error=ErrorData(
            message=message,
            code=code,
            query=query,
            details=details,
            suggestion=suggestion
        )
    )
