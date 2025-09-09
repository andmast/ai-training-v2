"""
FastAPI Backend Application - RewardOps Analytics POC
Following the documented API patterns and MCP integration guidelines.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ValidationError
from typing import List, Dict, Any, Optional
import asyncio
import json
import logging
from datetime import datetime
import uuid
from json import JSONEncoder

# Import our modules following the documented structure
from agents.react_agent import ReActAgent
from api.schemas import (
    WebSocketMessage, QueryRequestMessage, MessageType,
    create_status_message, create_success_message, create_error_message,
    ConnectionEstablishedMessage, ProcessingStage
)
from utils.security import sanitize_input, validate_sql
from utils.caching import CacheManager
from utils.rate_limiting import RateLimiter

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DateTimeEncoder(JSONEncoder):
    """Custom JSON encoder to handle datetime objects."""
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)

# Initialize components
app = FastAPI(title="RewardOps Analytics POC", version="0.1.0")
cache_manager = CacheManager()
rate_limiter = RateLimiter(requests_per_minute=10)  # Allow more requests for testing

# Initialize agent (will be set in startup)
react_agent = None


@app.on_event("startup")
async def startup_event():
    """Initialize application on startup following documented patterns."""
    global react_agent
    
    logger.info("Starting RewardOps Analytics POC...")
    
    try:
        # Initialize ReAct agent
        react_agent = ReActAgent()
        await react_agent.initialize()
        
        logger.info("Backend startup completed successfully")
        
    except Exception as e:
        logger.error(f"Startup failed: {e}")
        # Don't crash - allow fallback operations


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down RewardOps Analytics POC...")
    
    try:
        # Cleanup MCP connections if available
        from mcp.mcp_client_manager import mcp_manager
        await mcp_manager.disconnect_all()
        
        logger.info("Backend shutdown completed successfully")
    except Exception as e:
        logger.error(f"Shutdown error: {e}")


# Configure CORS following security best practices
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


class ConnectionManager:
    """Manages WebSocket connections following documented patterns."""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, session_id: str):
        """Accept and manage new WebSocket connection."""
        await websocket.accept()
        self.active_connections[session_id] = websocket
        
        # Send connection established message
        connection_msg = ConnectionEstablishedMessage(
            id=f"conn_{uuid.uuid4().hex[:8]}",
            sessionId=session_id,
            data={"status": "connected", "serverTime": datetime.utcnow().isoformat()}
        )
        
        await self.send_message(session_id, connection_msg.dict())
        logger.info(f"WebSocket connected: {session_id}")
    
    def disconnect(self, session_id: str):
        """Handle WebSocket disconnection."""
        if session_id in self.active_connections:
            del self.active_connections[session_id]
            logger.info(f"WebSocket disconnected: {session_id}")
    
    async def send_message(self, session_id: str, message: Dict[str, Any]):
        """Send message to specific WebSocket connection."""
        if session_id in self.active_connections:
            try:
                websocket = self.active_connections[session_id]
                message_json = json.dumps(message, cls=DateTimeEncoder)
                logger.info(f"📤 [{session_id}] Sending response: {message.get('type', 'Unknown')} - {len(message_json)} bytes")
                logger.debug(f"📤 [{session_id}] Full response: {message_json}")
                await websocket.send_text(message_json)
            except Exception as e:
                logger.error(f"Failed to send message to {session_id}: {e}")
                self.disconnect(session_id)
    
    async def broadcast(self, message: Dict[str, Any]):
        """Broadcast message to all connected clients."""
        disconnected = []
        for session_id, websocket in self.active_connections.items():
            try:
                await websocket.send_text(json.dumps(message, cls=DateTimeEncoder))
            except Exception as e:
                logger.error(f"Failed to broadcast to {session_id}: {e}")
                disconnected.append(session_id)
        
        # Clean up disconnected clients
        for session_id in disconnected:
            self.disconnect(session_id)


# Global connection manager
connection_manager = ConnectionManager()


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time analytics queries.
    
    Follows the documented API contract for message handling.
    """
    session_id = f"session_{uuid.uuid4().hex[:8]}"
    
    try:
        await connection_manager.connect(websocket, session_id)
        
        while True:
            try:
                # Receive message from client
                data = await websocket.receive_text()
                logger.info(f"📥 [{session_id}] Received message: {data}")
                message_data = json.loads(data)
                
                # Normalize message format for backward compatibility
                if message_data.get("type") == "query":
                    # Convert simplified format to full format
                    timestamp = message_data.get("timestamp")
                    if isinstance(timestamp, (int, float)):
                        # Convert Unix timestamp to ISO format
                        timestamp = datetime.fromtimestamp(timestamp / 1000).isoformat()
                    elif not timestamp:
                        timestamp = datetime.utcnow().isoformat()
                    
                    normalized_message = {
                        "id": message_data.get("id", f"query_{uuid.uuid4().hex[:8]}"),
                        "type": "QUERY_REQUEST",
                        "query": message_data.get("query", ""),
                        "sessionId": message_data.get("sessionId", session_id),
                        "timestamp": timestamp
                    }
                    logger.info(f"🔄 [{session_id}] Normalized message format from 'query' to 'QUERY_REQUEST'")
                    message_data = normalized_message
                
                # Validate message format
                try:
                    # Try to parse as QueryRequestMessage
                    if message_data.get("type") == MessageType.QUERY_REQUEST:
                        logger.info(f"🔍 [{session_id}] Processing QUERY_REQUEST: {message_data.get('query', 'No query found')}")
                        query_msg = QueryRequestMessage(**message_data)
                        await handle_query_request(query_msg, session_id)
                    
                    elif message_data.get("type") == MessageType.PING:
                        logger.info(f"🏓 [{session_id}] Processing PING")
                        # Respond to ping with pong
                        pong_response = {
                            "id": f"pong_{uuid.uuid4().hex[:8]}",
                            "timestamp": datetime.utcnow().isoformat(),
                            "type": MessageType.PONG,
                            "sessionId": session_id
                        }
                        logger.info(f"📤 [{session_id}] Sending PONG response")
                        await connection_manager.send_message(session_id, pong_response)
                    
                    elif message_data.get("type") == MessageType.DISCONNECT:
                        logger.info(f"Client requested disconnect: {session_id}")
                        break
                    
                    else:
                        # Unknown message type
                        error_msg = create_error_message(
                            session_id=session_id,
                            message="Unknown message type",
                            code="INVALID_MESSAGE_TYPE"
                        )
                        await connection_manager.send_message(session_id, error_msg.dict())
                
                except ValidationError as e:
                    # Invalid message format
                    error_msg = create_error_message(
                        session_id=session_id,
                        message="Invalid message format",
                        code="VALIDATION_ERROR",
                        details={"validation_errors": str(e)}
                    )
                    await connection_manager.send_message(session_id, error_msg.dict())
                
            except json.JSONDecodeError:
                # Invalid JSON
                error_msg = create_error_message(
                    session_id=session_id,
                    message="Invalid JSON format",
                    code="JSON_ERROR"
                )
                await connection_manager.send_message(session_id, error_msg.dict())
                
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected: {session_id}")
    except Exception as e:
        logger.error(f"WebSocket error for {session_id}: {e}")
    finally:
        connection_manager.disconnect(session_id)


async def create_chart_config(data: List[Dict[str, Any]], query: str) -> Dict[str, Any]:
    """Create chart configuration for visualization."""
    if not data:
        return {
            "type": "bar",
            "data": [],
            "labels": ["No Data"],
            "title": "No Data Available",
            "currency": False
        }
    
    query_lower = query.lower()
    
    # Determine chart type and extract data
    if "merchant" in query_lower and "redemption" in query_lower:
        labels = [item.get("company_name", "Unknown") for item in data]
        values = [item.get("total_redemption", 0) for item in data]
        title = "Top Merchants by Redemption Value"
        currency = True
    elif "revenue" in query_lower:
        labels = [item.get("date", str(i)) for i, item in enumerate(data)]
        values = [item.get("revenue", 0) for item in data]
        title = "Revenue Trend"
        currency = True
    elif "count" in query_lower:
        labels = ["Total"]
        values = [data[0].get("count", 0) if data else 0]
        title = "Total Count"
        currency = False
    else:
        # Generic handling
        labels = [f"Item {i+1}" for i in range(len(data))]
        values = [list(item.values())[0] if item else 0 for item in data]
        title = "Data Analysis"
        currency = False
    
    return {
        "type": "bar",
        "data": values,
        "labels": labels,
        "title": title,
        "currency": currency,
        "options": {
            "responsive": True,
            "maintainAspectRatio": False,
            "plugins": {
                "title": {
                    "display": True,
                    "text": title,
                    "font": {"size": 16}
                },
                "legend": {
                    "display": True,
                    "position": "top"
                }
            },
            "scales": {
                "y": {
                    "beginAtZero": True,
                    "grid": {"color": "rgba(0, 0, 0, 0.1)"}
                },
                "x": {
                    "grid": {"color": "rgba(0, 0, 0, 0.1)"}
                }
            },
            "animation": {
                "duration": 1000,
                "easing": "easeInOutQuart"
            }
        }
    }


def generate_insights(data: List[Dict[str, Any]], query: str) -> List[str]:
    """Generate AI insights from the data."""
    insights = []
    
    if not data:
        return ["No data available for analysis."]
    
    query_lower = query.lower()
    
    try:
        if "merchant" in query_lower and len(data) >= 2:
            top_merchant = data[0]
            insights.append(f"Top merchant leads with ${top_merchant.get('total_redemption', 0):,.2f} in redemptions")
            
            if len(data) >= 2:
                second_merchant = data[1]
                insights.append(f"Second merchant follows with ${second_merchant.get('total_redemption', 0):,.2f}")
        
        elif "count" in query_lower and data:
            count = data[0].get("count", 0)
            insights.append(f"Total of {count:,} records found in the database")
        
        elif "revenue" in query_lower and len(data) > 1:
            total_revenue = sum(item.get("revenue", 0) for item in data)
            insights.append(f"Total revenue over the period: ${total_revenue:,.2f}")
            
            avg_revenue = total_revenue / len(data)
            insights.append(f"Average daily revenue: ${avg_revenue:,.2f}")
        
        else:
            insights.append(f"Analysis shows {len(data)} data points")
            
    except Exception as e:
        logger.error(f"Error generating insights: {e}")
        insights.append("Data analysis completed successfully")
    
    return insights


def generate_summary(data: List[Dict[str, Any]], query: str) -> str:
    """Generate summary of findings."""
    if not data:
        return "No data found matching your query."
    
    query_lower = query.lower()
    
    if "merchant" in query_lower:
        return f"Found {len(data)} merchants ranked by redemption value. The analysis shows clear performance leaders in your merchant network."
    elif "revenue" in query_lower:
        return f"Revenue analysis shows {len(data)} data points over the selected time period with detailed trend information."
    elif "count" in query_lower:
        return f"Query returned a total count of {data[0].get('count', 0):,} records from the database."
    else:
        return f"Analysis completed successfully with {len(data)} data points returned."


async def handle_query_request(query_msg: QueryRequestMessage, session_id: str):
    """
    Handle query request following the documented processing stages.
    
    Args:
        query_msg: Validated query request message
        session_id: WebSocket session identifier
    """
    logger.info(f"🚀 [{session_id}] Starting query processing for: '{query_msg.query}'")
    
    try:
        # Rate limiting check
        logger.info(f"⏱️ [{session_id}] Checking rate limits...")
        if not await rate_limiter.is_allowed(session_id):
            logger.warning(f"🚫 [{session_id}] Rate limit exceeded")
            error_msg = create_error_message(
                session_id=session_id,
                message="Rate limit exceeded. Please wait before sending another query.",
                code="RATE_LIMIT_ERROR",
                suggestion="Wait a few seconds and try again."
            )
            await connection_manager.send_message(session_id, error_msg.dict())
            return
        
        # Sanitize input
        logger.info(f"🧹 [{session_id}] Sanitizing query input...")
        sanitized_query = sanitize_input(query_msg.query)
        logger.info(f"✅ [{session_id}] Sanitized query: '{sanitized_query}'")
        
        if not sanitized_query:
            logger.error(f"❌ [{session_id}] Query failed sanitization")
            error_msg = create_error_message(
                session_id=session_id,
                message="Invalid or empty query after sanitization",
                code="INVALID_QUERY",
                suggestion="Please provide a valid analytics query."
            )
            await connection_manager.send_message(session_id, error_msg.dict())
            return
        
        # Fallback to ReAct agent (use this as primary for now since it works)
        if react_agent:
            try:
                logger.info(f"🔗 [{session_id}] Using ReAct agent for WebSocket query processing")
                result = await react_agent.process_query(
                    query=sanitized_query,
                    session_id=session_id,
                    preferences=query_msg.preferences.dict() if query_msg.preferences else None
                )
                
                # Send the result in WebSocket format expected by frontend
                await connection_manager.send_message(session_id, {
                    "type": "query_response", 
                    "response": result
                })
                return
                
            except Exception as e:
                logger.error(f"ReAct agent processing failed: {e}")
                error_msg = create_error_message(
                    session_id=session_id,
                    message=f"Query processing failed: {str(e)}",
                    code="PROCESSING_ERROR",
                    query=sanitized_query,
                    suggestion="Please try rephrasing your query or contact support if the issue persists."
                )
                await connection_manager.send_message(session_id, error_msg.dict())
                return
        
        # Process query - try WebSocket MCP bridge as backup only
        try:
            logger.info(f"🔗 [{session_id}] Attempting WebSocket MCP bridge...")
            from websocket_mcp_bridge import handle_mcp_query
            
            logger.info(f"🔍 [{session_id}] Calling MCP bridge with query: {sanitized_query}")
            
            # Handle query using MCP bridge in WebSocket context
            bridge_result = await handle_mcp_query(sanitized_query)
            logger.info(f"✅ [{session_id}] MCP bridge result type: {bridge_result.get('type', 'Unknown')}")
            
            if bridge_result.get("type") == "SUCCESS":
                logger.info(f"🎉 [{session_id}] MCP bridge SUCCESS - creating analytics response")
                
                # Send status update
                status_msg = create_status_message(
                    session_id=session_id,
                    stage=ProcessingStage.EXECUTING_QUERY,
                    message="Processing query with real database..."
                )
                await connection_manager.send_message(session_id, status_msg.dict())
                
                # Create analytics response format similar to HTTP endpoint
                result_data = bridge_result["result"]
                
                # Generate visualization data
                data = result_data.get("data", [])
                sql = result_data.get("sql", "")
                
                # Create chart configuration
                chart_config = await create_chart_config(data, sanitized_query)
                
                # Create table configuration  
                table_config = {
                    "data": data,
                    "sql": sql,
                    "count": len(data),
                    "executionTime": result_data.get("execution_time", 0.0)
                }
                
                # Generate AI insights
                insights = generate_insights(data, sanitized_query)
                summary = generate_summary(data, sanitized_query)
                
                # Create full analytics response
                analytics_response = {
                    "type": "SUCCESS",
                    "sessionId": session_id,
                    "data": {
                        "query": sanitized_query,
                        "result": {
                            "data": data,
                            "sql": sql,
                            "count": len(data),
                            "executionTime": result_data.get("execution_time", 0.0)
                        },
                        "visualization": {
                            "chart": chart_config,
                            "table": table_config,
                            "insights": insights,
                            "summary": summary
                        },
                        "processingTime": bridge_result.get("processingTime", 0.0),
                        "iterations": 1
                    }
                }
                
                # Send response in the format expected by frontend
                await connection_manager.send_message(session_id, {
                    "type": "query_response",
                    "response": analytics_response
                })
                return
            
        except ImportError:
            logger.info("WebSocket MCP bridge not available")
        except Exception as e:
            logger.warning(f"WebSocket MCP bridge failed: {e}")
                
            except Exception as e:
                logger.error(f"Query processing failed: {e}")
                error_msg = create_error_message(
                    session_id=session_id,
                    message=f"Query processing failed: {str(e)}",
                    code="PROCESSING_ERROR",
                    query=sanitized_query,
                    suggestion="Please try rephrasing your query or contact support if the issue persists."
                )
                await connection_manager.send_message(session_id, error_msg.dict())
        else:
            # Fallback if agent not available
            error_msg = create_error_message(
                session_id=session_id,
                message="Analytics engine not available",
                code="SERVICE_UNAVAILABLE",
                suggestion="Please try again in a few moments."
            )
            await connection_manager.send_message(session_id, error_msg.dict())
    
    except Exception as e:
        logger.error(f"Error handling query request: {e}")
        error_msg = create_error_message(
            session_id=session_id,
            message="Internal server error",
            code="INTERNAL_ERROR"
        )
        await connection_manager.send_message(session_id, error_msg.dict())


# Health check endpoints following documented patterns
@app.get("/", response_model=dict)
async def root():
    """Root endpoint - basic health check"""
    return {
        "status": "healthy",
        "message": "RewardOps Analytics POC API is running",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Basic health check endpoint."""
    return {
        "status": "healthy", 
        "service": "analytics-backend",
        "timestamp": datetime.utcnow().isoformat()
    }


@app.get("/api/health")
async def api_health_check():
    """API health check endpoint with detailed status."""
    
    # Check MCP client status
    mcp_status = {}
    try:
        from mcp.mcp_client_manager import mcp_manager
        mcp_status = await mcp_manager.get_server_status()
    except Exception as e:
        logger.error(f"Error checking MCP status: {e}")
        mcp_status = {"error": str(e)}
    
    return {
        "status": "healthy",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat(),
        "agent": "initialized" if react_agent else "not_initialized",
        "mcp_servers": mcp_status,
        "active_connections": len(connection_manager.active_connections)
    }


class AnalyticsQuery(BaseModel):
    """Analytics query request model."""
    query: str
    session_id: Optional[str] = None
    preferences: Optional[Dict[str, Any]] = None


@app.post("/analytics/query")
async def process_analytics_query(request: AnalyticsQuery):
    """
    Process an analytics query using the ReAct agent.
    Returns structured data with visualization options.
    """
    try:
        # Rate limiting check
        session_id = request.session_id or str(uuid.uuid4())
        if not await rate_limiter.is_allowed(session_id):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        
        # Sanitize the query
        sanitized_query = sanitize_input(request.query)
        if not sanitized_query:
            return JSONResponse(
                status_code=400, 
                content={"error": "Invalid query after sanitization"}
            )
        
        # Check cache first
        cache_key = f"{hash(sanitized_query)}_{hash(str(request.preferences))}"
        cached_result = await cache_manager.get("query", cache_key)
        if cached_result:
            return {"result": cached_result, "session_id": session_id, "cached": True}
        
        # Ensure agent is initialized
        if not react_agent:
            raise HTTPException(status_code=503, detail="Analytics engine not available")
        
        # Process query with ReAct agent
        result = await react_agent.process_query(
            query=sanitized_query,
            session_id=session_id,
            preferences=request.preferences
        )
        
        # Cache the result
        await cache_manager.set("query", cache_key, result)
        
        return {"result": result, "session_id": session_id, "cached": False}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing analytics query: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/database/schema")
async def get_database_schema():
    """Get database schema information."""
    try:
        # Check cache first
        cache_key = "schema"
        cached_schema = await cache_manager.get("database", cache_key)
        if cached_schema:
            return cached_schema
        
        # Get schema from MCP database client
        try:
            from mcp.mcp_client_manager import mcp_manager
            schema_result = await mcp_manager.call_tool(
                "database",
                "db-toolbox:get_schema",
                {}
            )
            
            if "error" in schema_result:
                raise HTTPException(status_code=500, detail=schema_result["error"])
            
            schema_data = schema_result.get("content", [{}])[0].get("text", {})
            
            result = {
                "schema": schema_data,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting schema: {e}")
            # Fallback schema
            result = {
                "schema": {
                    "tables": [
                        "orders", "companies", "order_amounts", "members", 
                        "offers", "coupons", "addresses", "programs"
                    ],
                    "note": "Fallback schema - MCP client unavailable"
                },
                "timestamp": datetime.utcnow().isoformat()
            }
        
        # Cache the result
        await cache_manager.set("database", cache_key, result, ttl=3600)  # 1 hour
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting database schema: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/mcp/status")
async def get_mcp_status():
    """Get status of all MCP servers."""
    try:
        from mcp.mcp_client_manager import mcp_manager
        
        status = await mcp_manager.get_server_status()
        tools = await mcp_manager.list_tools()
        
        return {
            "servers": status,
            "tools": tools,
            "initialized": mcp_manager.initialized,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting MCP status: {e}")
        return {
            "error": str(e),
            "servers": {},
            "tools": [],
            "initialized": False,
            "timestamp": datetime.utcnow().isoformat()
        }


# Error handlers
@app.exception_handler(ValidationError)
async def validation_exception_handler(request: Request, exc: ValidationError):
    """Handle Pydantic validation errors."""
    return JSONResponse(
        status_code=422,
        content={
            "error": "Validation Error",
            "details": exc.errors(),
            "message": "Invalid request format"
        }
    )


@app.exception_handler(500)
async def internal_server_error_handler(request: Request, exc: Exception):
    """Handle internal server errors."""
    logger.error(f"Internal server error: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": "An unexpected error occurred",
            "timestamp": datetime.utcnow().isoformat()
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
