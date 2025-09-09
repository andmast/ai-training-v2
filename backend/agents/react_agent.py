"""
ReAct Agent for Natural Language Analytics

Following the Development Patterns for proper async-first design and error handling.
"""

import asyncio
import logging
import json
import time
from datetime import datetime
from typing import Dict, List, Optional, Any, AsyncGenerator
from dataclasses import dataclass
from enum import Enum

# Import MCP manager and API schemas
from mcp.mcp_client_manager import mcp_manager
from api.schemas import (
    ProcessingStage, QueryResult, ChartConfiguration, 
    VisualizationData, create_status_message
)

logger = logging.getLogger(__name__)


class QueryProcessingError(Exception):
    """Error during query processing."""
    pass


class DatabaseError(Exception):
    """Database operation error."""
    pass


class VisualizationError(Exception):
    """Visualization generation error."""
    pass


@dataclass
class ReActThought:
    """Represents a thought in the ReAct reasoning process."""
    query: str
    analysis: str
    action_plan: str
    expected_outcome: str


@dataclass 
class ReActAction:
    """Represents an action in the ReAct process."""
    type: str
    tool: str
    parameters: Dict[str, Any]
    reasoning: str


@dataclass
class ReActObservation:
    """Represents an observation from action execution."""
    success: bool
    data: Any
    error: Optional[str] = None
    execution_time: float = 0.0


class SessionManager:
    """Simple session manager for test compatibility."""
    
    def __init__(self):
        self.active_sessions = {}
    
    def add_session(self, session_id: str, session_data: Dict):
        self.active_sessions[session_id] = session_data
    
    def remove_session(self, session_id: str):
        if session_id in self.active_sessions:
            del self.active_sessions[session_id]
    
    def cleanup_old_sessions(self, max_sessions: int = 50):
        if len(self.active_sessions) > max_sessions:
            # Keep the most recent sessions
            sorted_sessions = sorted(
                self.active_sessions.items(),
                key=lambda x: x[1].get("created_at", ""),
                reverse=True
            )
            
            # Keep only the most recent ones
            self.active_sessions = dict(sorted_sessions[:max_sessions])


class ReActAgent:
    """
    ReAct Agent for processing natural language analytics queries.
    
    Follows the documented patterns for async-first design, proper error handling,
    and structured reasoning process.
    """
    
    def __init__(self, timeout: int = 60):
        """Initialize the ReAct agent."""
        self.timeout = timeout
        self.query_cache = {}
        self.max_iterations = 3
        self.cache_ttl = 300  # 5 minutes
        self.session_manager = SessionManager()
        
    async def initialize(self):
        """Initialize the agent and its dependencies."""
        logger.info("Initializing ReAct agent...")
        
        try:
            # Initialize MCP client manager
            await mcp_manager.initialize()
            logger.info("ReAct agent initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize ReAct agent: {e}")
            # Don't raise - allow agent to work with fallbacks
    
    async def process_query(
        self, 
        query: str, 
        session_id: Optional[str] = None,
        preferences: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process a natural language analytics query.
        
        Args:
            query: The natural language query from the user
            session_id: WebSocket session identifier
            preferences: Optional query preferences
            
        Returns:
            Final query result with visualization data
        """
        start_time = time.time()
        session_id = session_id or f"session_{int(time.time())}"
        
        try:
            # Validate input
            if not query or len(query.strip()) < 3:
                raise QueryProcessingError("Query too short or empty")
            
            # Check cache first
            cache_key = f"{query.strip().lower()}_{hash(str(preferences))}"
            if cache_key in self.query_cache:
                cached_result = self.query_cache[cache_key]
                if time.time() - cached_result["timestamp"] < self.cache_ttl:
                    logger.info(f"Returning cached result for query: {query}")
                    return cached_result["result"]
            
            # Process query through ReAct methodology
            result = await self._process_query_with_react(query, session_id, preferences)
            
            # Cache the result
            self.query_cache[cache_key] = {
                "result": result,
                "timestamp": time.time()
            }
            
            return result
            
        except asyncio.TimeoutError:
            return {
                "type": "ERROR",
                "error": {
                    "message": f"Query timeout after {self.timeout} seconds",
                    "code": "TIMEOUT_ERROR",
                    "query": query
                },
                "sessionId": session_id
            }
            
        except Exception as e:
            logger.error(f"Error processing query '{query}': {e}")
            return {
                "type": "ERROR", 
                "error": {
                    "message": str(e),
                    "code": "PROCESSING_ERROR",
                    "query": query,
                    "suggestion": "Please try rephrasing your query or check your data."
                },
                "sessionId": session_id
            }
    
    async def _process_query_with_react(
        self,
        query: str,
        session_id: str,
        preferences: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Process query using ReAct methodology."""
        
        processing_start = time.time()
        iterations = 0
        
        while iterations < self.max_iterations:
            iterations += 1
            
            try:
                # Step 1: Think - Analyze the query
                thought = await self._think(query, iterations)
                
                # Step 2: Act - Plan and execute action
                action = await self._plan_action(query, thought, preferences)
                
                # Step 3: Observe - Execute action and get results
                observation = await self._execute_action(action)
                
                # Step 4: Check if we have a successful result
                if observation.success and observation.data:
                    # Generate visualization
                    visualization = await self._create_visualization(
                        observation.data, action, preferences
                    )
                    
                    # Create final response
                    processing_time = time.time() - processing_start
                    
                    return {
                        "type": "SUCCESS",
                        "sessionId": session_id,
                        "data": {
                            "query": query,
                            "result": QueryResult(
                                data=observation.data.get("data", []),
                                sql=observation.data.get("sql"),
                                count=observation.data.get("count", 0),
                                executionTime=observation.execution_time
                            ).dict(),
                            "visualization": visualization.dict() if visualization else None,
                            "processingTime": processing_time,
                            "iterations": iterations
                        }
                    }
                
                else:
                    # If observation failed, try to refine the approach
                    if iterations < self.max_iterations:
                        logger.warning(f"Iteration {iterations} failed: {observation.error}")
                        continue
                    else:
                        raise QueryProcessingError(f"Failed after {iterations} iterations: {observation.error}")
                        
            except Exception as e:
                if iterations < self.max_iterations:
                    logger.warning(f"Iteration {iterations} error: {e}, retrying...")
                    continue
                else:
                    raise
        
        raise QueryProcessingError(f"Maximum iterations ({self.max_iterations}) exceeded")
    
    async def _think(self, query: str, iteration: int) -> ReActThought:
        """Analyze the query and plan the approach."""
        
        query_lower = query.lower().strip()
        
        # Analyze query intent
        if any(word in query_lower for word in ["top", "best", "highest", "most"]):
            if any(word in query_lower for word in ["merchant", "company", "vendor"]):
                analysis = "User wants to see top-performing merchants"
                action_plan = "Query merchant data ordered by performance metrics"
            elif any(word in query_lower for word in ["product", "item"]):
                analysis = "User wants to see top-performing products"
                action_plan = "Query product sales data"
            else:
                analysis = "User wants to see top performers in some category"
                action_plan = "Identify category and query relevant data"
        
        elif any(word in query_lower for word in ["revenue", "sales", "earnings", "money"]):
            analysis = "User wants revenue/financial analysis"
            action_plan = "Query financial data with time series or aggregations"
        
        elif any(word in query_lower for word in ["trend", "over time", "growth", "decline"]):
            analysis = "User wants trend analysis"
            action_plan = "Query time-series data and create line charts"
        
        elif any(word in query_lower for word in ["count", "total", "number", "how many"]):
            analysis = "User wants count/quantity information"
            action_plan = "Query count aggregations"
        
        else:
            analysis = "General data exploration query"
            action_plan = "Query relevant data and present in suitable format"
        
        return ReActThought(
            query=query,
            analysis=analysis,
            action_plan=action_plan,
            expected_outcome="Structured data suitable for visualization"
        )
    
    async def _plan_action(
        self, 
        query: str, 
        thought: ReActThought,
        preferences: Optional[Dict[str, Any]] = None
    ) -> ReActAction:
        """Plan the specific action to take based on the thought."""
        
        query_lower = query.lower().strip()
        
        # Determine query type and generate appropriate SQL
        if "merchant" in query_lower and any(word in query_lower for word in ["top", "redemption", "best"]):
            # Extract limit if specified
            limit = self._extract_number(query, default=5)
            
            sql = f"""
            SELECT 
                c.name as company_name,
                SUM(oa.amount_subunit / 100.0) as total_redemption,
                COUNT(DISTINCT o.id) as order_count,
                AVG(oa.amount_subunit / 100.0) as avg_order_value
            FROM companies c
            JOIN programs p ON c.id = p.company_id 
            JOIN orders o ON p.id = o.program_id 
            JOIN order_amounts oa ON o.id = oa.order_id 
            WHERE o.fulfillment_status = 'COMPLETE' 
              AND oa.type = 'PAYMENT_TRANSACTION'
            GROUP BY c.id, c.name 
            ORDER BY total_redemption DESC 
            LIMIT {limit}
            """
            
            return ReActAction(
                type="database_query",
                tool="db-toolbox:execute_query",
                parameters={"sql": sql.strip()},
                reasoning=f"Query top {limit} merchants by redemption value"
            )
        
        elif "revenue" in query_lower:
            sql = """
            SELECT 
                DATE(created_at) as date,
                SUM(total_amount) as revenue,
                COUNT(*) as orders
            FROM orders 
            WHERE created_at >= CURRENT_DATE - INTERVAL '30 days'
            GROUP BY DATE(created_at)
            ORDER BY date
            """
            
            return ReActAction(
                type="database_query", 
                tool="db-toolbox:execute_query",
                parameters={"sql": sql.strip()},
                reasoning="Query revenue trend over last 30 days"
            )
        
        elif any(word in query_lower for word in ["count", "total", "number"]) and "order" in query_lower:
            sql = "SELECT COUNT(*) as count FROM orders"
            
            return ReActAction(
                type="database_query",
                tool="db-toolbox:execute_query", 
                parameters={"sql": sql},
                reasoning="Count total orders in database"
            )
        
        elif any(word in query_lower for word in ["recent", "latest", "last"]):
            limit = self._extract_number(query, default=10)
            sql = f"SELECT * FROM orders ORDER BY created_at DESC LIMIT {limit}"
            
            return ReActAction(
                type="database_query",
                tool="db-toolbox:execute_query",
                parameters={"sql": sql},
                reasoning=f"Fetch {limit} most recent orders"
            )
        
        else:
            # Generic query
            sql = "SELECT * FROM orders LIMIT 10"
            
            return ReActAction(
                type="database_query",
                tool="db-toolbox:execute_query",
                parameters={"sql": sql},
                reasoning="Generic data exploration query"
            )
    
    def _extract_number(self, text: str, default: int = 5) -> int:
        """Extract number from text, return default if not found."""
        import re
        numbers = re.findall(r'\d+', text)
        if numbers:
            return min(int(numbers[0]), 100)  # Cap at 100 for safety
        return default
    
    async def _execute_action(self, action: ReActAction) -> ReActObservation:
        """Execute the planned action using MCP tools."""
        
        start_time = time.time()
        
        try:
            if action.type == "database_query":
                # Use MCP database client
                result = await mcp_manager.call_tool(
                    "database",
                    action.tool,
                    action.parameters
                )
                
                execution_time = time.time() - start_time
                
                if "error" in result:
                    return ReActObservation(
                        success=False,
                        data=None,
                        error=result["error"],
                        execution_time=execution_time
                    )
                
                # Extract data from MCP response
                if "content" in result and result["content"]:
                    data = result["content"][0].get("text", {})
                    return ReActObservation(
                        success=True,
                        data=data,
                        execution_time=execution_time
                    )
                else:
                    return ReActObservation(
                        success=False,
                        data=None,
                        error="No data returned from database",
                        execution_time=execution_time
                    )
            
            else:
                return ReActObservation(
                    success=False,
                    data=None,
                    error=f"Unknown action type: {action.type}",
                    execution_time=time.time() - start_time
                )
                
        except Exception as e:
            logger.error(f"Action execution failed: {e}")
            return ReActObservation(
                success=False,
                data=None,
                error=str(e),
                execution_time=time.time() - start_time
            )
    
    async def _create_visualization(
        self,
        data: Dict[str, Any],
        action: ReActAction,
        preferences: Optional[Dict[str, Any]] = None
    ) -> Optional[VisualizationData]:
        """Create visualization using Vizro MCP client."""
        
        try:
            query_data = data.get("data", [])
            if not query_data:
                return None
            
            # Determine chart type based on data and query
            chart_type = self._determine_chart_type(query_data, action, preferences)
            
            # Create chart configuration
            chart_config = await self._generate_chart_config(
                query_data, chart_type, action
            )
            
            # Generate insights
            insights = self._generate_insights(query_data, action)
            
            return VisualizationData(
                chart=chart_config,
                table=QueryResult(
                    data=query_data,
                    sql=data.get("sql"),
                    count=len(query_data),
                    executionTime=data.get("executionTime", 0)
                ),
                insights=insights,
                summary=self._generate_summary(query_data, action)
            )
            
        except Exception as e:
            logger.error(f"Visualization creation failed: {e}")
            return None
    
    def _determine_chart_type(
        self,
        data: List[Dict[str, Any]],
        action: ReActAction,
        preferences: Optional[Dict[str, Any]] = None
    ) -> str:
        """Determine appropriate chart type for the data."""
        
        if preferences and preferences.get("chartType"):
            return preferences["chartType"]
        
        # Check if data has date fields (time series)
        if data and any("date" in str(key).lower() for key in data[0].keys()):
            return "line"
        
        # Check if data is categorical ranking
        if "redemption" in action.reasoning.lower() or "top" in action.reasoning.lower():
            return "bar"
        
        # Check if it's a single count value
        if len(data) == 1 and "count" in data[0]:
            return "bar"
        
        # Default to bar chart
        return "bar"
    
    async def _generate_chart_config(
        self,
        data: List[Dict[str, Any]],
        chart_type: str,
        action: ReActAction
    ) -> ChartConfiguration:
        """Generate Chart.js configuration."""
        
        # Use Vizro MCP client to generate chart
        viz_data = {
            "chart_type": chart_type,
            "data": data,
            "title": self._generate_chart_title(action)
        }
        
        chart_config = await mcp_manager.call_tool(
            "vizro",
            "vizro-mcp:create_chart",
            viz_data
        )
        
        if "error" in chart_config:
            # Fallback to simple configuration
            return self._create_fallback_chart(data, chart_type, action)
        
        config_data = chart_config.get("content", [{}])[0].get("text", {})
        
        return ChartConfiguration(
            type=config_data.get("type", chart_type),
            data=config_data.get("data", {}).get("datasets", [{}])[0].get("data", []),
            labels=config_data.get("data", {}).get("labels", []),
            title=config_data.get("options", {}).get("plugins", {}).get("title", {}).get("text", "Chart"),
            currency="redemption" in action.reasoning.lower() or "revenue" in action.reasoning.lower(),
            options=config_data.get("options", {})
        )
    
    def _create_fallback_chart(
        self,
        data: List[Dict[str, Any]],
        chart_type: str,
        action: ReActAction
    ) -> ChartConfiguration:
        """Create fallback chart configuration."""
        
        if not data:
            return ChartConfiguration(
                type="bar",
                data=[0],
                labels=["No Data"],
                title="No Data Available"
            )
        
        # Extract labels and values
        labels = []
        values = []
        
        for item in data:
            if isinstance(item, dict):
                # Find appropriate label and value fields
                label = item.get("name") or item.get("date") or str(item.get("id", "Item"))
                value = item.get("total_redemption") or item.get("revenue") or item.get("count") or item.get("amount") or 0
                
                labels.append(str(label))
                values.append(float(value) if isinstance(value, (int, float)) else 0)
        
        return ChartConfiguration(
            type=chart_type,
            data=values,
            labels=labels,
            title=self._generate_chart_title(action),
            currency="redemption" in action.reasoning.lower() or "revenue" in action.reasoning.lower()
        )
    
    def _generate_chart_title(self, action: ReActAction) -> str:
        """Generate appropriate chart title."""
        reasoning = action.reasoning.lower()
        
        if "merchant" in reasoning and "redemption" in reasoning:
            return "Top Merchants by Redemption Value"
        elif "revenue" in reasoning:
            return "Revenue Trend"
        elif "count" in reasoning and "order" in reasoning:
            return "Total Orders"
        elif "recent" in reasoning:
            return "Recent Orders"
        else:
            return "Data Analysis"
    
    def _generate_insights(self, data: List[Dict[str, Any]], action: ReActAction) -> List[str]:
        """Generate insights from the data."""
        insights = []
        
        if not data:
            return ["No data available for analysis."]
        
        try:
            if "merchant" in action.reasoning.lower() and len(data) >= 2:
                top_merchant = data[0]
                insights.append(f"{top_merchant.get('name', 'Top merchant')} leads with ${top_merchant.get('total_redemption', 0):,.2f} in redemptions")
                
                if len(data) >= 2:
                    second_merchant = data[1]
                    insights.append(f"{second_merchant.get('name', 'Second merchant')} follows with ${second_merchant.get('total_redemption', 0):,.2f}")
            
            elif "count" in str(data[0]).lower():
                count = data[0].get("count", 0)
                insights.append(f"Total of {count:,} records found in the database")
            
            elif "revenue" in action.reasoning.lower():
                if len(data) > 1:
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
    
    def _generate_summary(self, data: List[Dict[str, Any]], action: ReActAction) -> str:
        """Generate summary of findings."""
        
        if not data:
            return "No data found matching your query."
        
        reasoning = action.reasoning.lower()
        
        if "merchant" in reasoning:
            return f"Found {len(data)} merchants ranked by redemption value. The analysis shows clear performance leaders in your merchant network."
        elif "revenue" in reasoning:
            return f"Revenue analysis shows {len(data)} data points over the selected time period with detailed trend information."
        elif "count" in reasoning:
            return f"Query returned a total count of {data[0].get('count', 0):,} records from the database."
        else:
            return f"Analysis completed successfully with {len(data)} data points returned."
