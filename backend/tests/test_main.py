"""
FastAPI Backend Test Suite - Initial Failing Tests
Test-Driven Development for RewardOps Admin Analytics POC

This test suite establishes the contract for our FastAPI backend including:
- Basic FastAPI server connectivity
- WebSocket connection functionality  
- ReAct agent orchestration
- MCP integration points
- Database connectivity
- Natural language query processing
"""

import pytest
import asyncio
from fastapi.testclient import TestClient
from fastapi.websockets import WebSocket
from httpx import AsyncClient
import json


class TestBasicConnectivity:
    """Test basic FastAPI server functionality and health checks"""
    
    def test_app_exists(self):
        """Test that FastAPI app can be imported and created"""
        # This will fail until we create the main.py file
        from backend.main import app
        assert app is not None
        
    def test_health_endpoint(self):
        """Test basic health check endpoint"""
        from backend.main import app
        client = TestClient(app)
        
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy", "service": "analytics-backend"}
        
    def test_cors_middleware(self):
        """Test CORS is properly configured for frontend communication"""
        from backend.main import app
        client = TestClient(app)
        
        # Preflight request
        headers = {
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type"
        }
        response = client.options("/analytics/query", headers=headers)
        assert response.status_code == 200
        assert "access-control-allow-origin" in response.headers


class TestWebSocketConnectivity:
    """Test WebSocket functionality for real-time communication"""
    
    @pytest.mark.asyncio
    async def test_websocket_connection(self):
        """Test WebSocket connection can be established"""
        from backend.main import app
        
        with TestClient(app) as client:
            with client.websocket_connect("/ws/analytics") as websocket:
                assert websocket is not None
                
    @pytest.mark.asyncio
    async def test_websocket_echo(self):
        """Test basic WebSocket message echo functionality"""
        from backend.main import app
        
        with TestClient(app) as client:
            with client.websocket_connect("/ws/analytics") as websocket:
                test_message = {"type": "ping", "data": "test"}
                websocket.send_json(test_message)
                
                response = websocket.receive_json()
                assert response["type"] == "pong"
                assert response["data"] == "test"
                
    @pytest.mark.asyncio
    async def test_websocket_analytics_query(self):
        """Test WebSocket analytics query processing"""
        from backend.main import app
        
        with TestClient(app) as client:
            with client.websocket_connect("/ws/analytics") as websocket:
                query_message = {
                    "type": "analytics_query",
                    "query": "Show me top 5 merchants by redemption value",
                    "session_id": "test-session-123"
                }
                websocket.send_json(query_message)
                
                # Should receive status update
                status_response = websocket.receive_json()
                assert status_response["type"] == "STATUS_UPDATE"
                assert status_response["message"] == "Processing query..."
                
                # Should receive final result
                result_response = websocket.receive_json()
                assert result_response["type"] == "SUCCESS"
                assert "ui_components" in result_response


class TestReActAgent:
    """Test ReAct agent orchestration and decision-making"""
    
    def test_agent_initialization(self):
        """Test ReAct agent can be created and initialized"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        assert agent is not None
        assert agent.mcp_clients is not None
        
    @pytest.mark.asyncio
    async def test_agent_process_query(self):
        """Test agent can process natural language queries"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        query = "Show me top 5 merchants by redemption value"
        
        result = await agent.process_query(query)
        assert result is not None
        assert "thought" in result
        assert "action" in result
        assert "observation" in result
        assert "ui_components" in result
        
    @pytest.mark.asyncio
    async def test_agent_database_interaction(self):
        """Test agent can interact with database through MCP"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        query = "What tables are available in the database?"
        
        result = await agent.process_query(query)
        assert result["action"]["tool"] == "db-query"
        assert "schema" in result["observation"]
        
    @pytest.mark.asyncio
    async def test_agent_chart_generation(self):
        """Test agent can generate chart configurations"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        query = "Create a bar chart of merchant redemptions"
        
        result = await agent.process_query(query)
        assert "chart_config" in result["ui_components"]
        assert result["ui_components"]["chart_config"]["type"] == "bar"


class TestMCPIntegration:
    """Test MCP (Model Context Protocol) integrations"""
    
    def test_database_mcp_client(self):
        """Test database MCP client initialization"""
        from backend.mcp.database_client import DatabaseMCPClient
        
        client = DatabaseMCPClient()
        assert client is not None
        assert client.connection_string is not None
        
    @pytest.mark.asyncio
    async def test_database_mcp_query(self):
        """Test database MCP can execute queries"""
        from backend.mcp.database_client import DatabaseMCPClient
        
        client = DatabaseMCPClient()
        result = await client.execute_query("SELECT COUNT(*) FROM merchants")
        
        assert result is not None
        assert "data" in result
        
    def test_llm_sandbox_mcp_client(self):
        """Test LLM sandbox MCP client initialization"""
        from backend.mcp.llm_sandbox_client import LLMSandboxMCPClient
        
        client = LLMSandboxMCPClient()
        assert client is not None
        
    @pytest.mark.asyncio
    async def test_llm_sandbox_chart_generation(self):
        """Test LLM sandbox can generate chart configurations"""
        from backend.mcp.llm_sandbox_client import LLMSandboxMCPClient
        
        client = LLMSandboxMCPClient()
        data = [{"merchant": "Apple", "redemptions": 1000}, {"merchant": "Google", "redemptions": 800}]
        
        result = await client.generate_chart_config(data, "bar")
        assert result is not None
        assert result["type"] == "bar"
        assert "data" in result
        assert "options" in result


class TestAPIEndpoints:
    """Test RESTful API endpoints"""
    
    def test_analytics_query_endpoint(self):
        """Test POST /analytics/query endpoint"""
        from backend.main import app
        client = TestClient(app)
        
        payload = {
            "query": "Show me top 5 merchants by redemption value",
            "session_id": "test-session"
        }
        
        response = client.post("/analytics/query", json=payload)
        assert response.status_code == 200
        assert "result" in response.json()
        
    def test_analytics_history_endpoint(self):
        """Test GET /analytics/history endpoint"""
        from backend.main import app
        client = TestClient(app)
        
        response = client.get("/analytics/history/test-session")
        assert response.status_code == 200
        assert "queries" in response.json()
        
    def test_database_schema_endpoint(self):
        """Test GET /database/schema endpoint"""
        from backend.main import app
        client = TestClient(app)
        
        response = client.get("/database/schema")
        assert response.status_code == 200
        assert "tables" in response.json()


class TestErrorHandling:
    """Test error handling and validation"""
    
    def test_invalid_query_handling(self):
        """Test handling of invalid queries"""
        from backend.main import app
        client = TestClient(app)
        
        payload = {"query": "", "session_id": "test"}
        response = client.post("/analytics/query", json=payload)
        
        assert response.status_code == 400
        assert "error" in response.json()
        
    @pytest.mark.asyncio
    async def test_websocket_error_handling(self):
        """Test WebSocket error handling"""
        from backend.main import app
        
        with TestClient(app) as client:
            with client.websocket_connect("/ws/analytics") as websocket:
                invalid_message = {"type": "invalid", "malformed": True}
                websocket.send_json(invalid_message)
                
                response = websocket.receive_json()
                assert response["type"] == "ERROR"
                assert "message" in response
                
    @pytest.mark.asyncio
    async def test_database_connection_error(self):
        """Test database connection error handling"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        # This should handle connection errors gracefully
        result = await agent.process_query("SELECT * FROM non_existent_table")
        
        assert result["type"] == "ERROR"
        assert "database" in result["message"].lower()


class TestSecurityAndValidation:
    """Test security features and input validation"""
    
    def test_sql_injection_prevention(self):
        """Test SQL injection prevention"""
        from backend.main import app
        client = TestClient(app)
        
        malicious_query = "Show me merchants; DROP TABLE users; --"
        payload = {"query": malicious_query, "session_id": "test"}
        
        response = client.post("/analytics/query", json=payload)
        # Should either sanitize or reject malicious queries
        assert response.status_code in [200, 400]
        
    def test_rate_limiting(self):
        """Test rate limiting on API endpoints"""
        from backend.main import app
        client = TestClient(app)
        
        payload = {"query": "test query", "session_id": "test"}
        
        # Make multiple rapid requests
        responses = []
        for _ in range(10):
            response = client.post("/analytics/query", json=payload)
            responses.append(response.status_code)
            
        # Should implement rate limiting
        assert 429 in responses  # Too Many Requests
        
    def test_input_sanitization(self):
        """Test input sanitization"""
        from backend.utils.validation import sanitize_query
        
        malicious_input = "<script>alert('xss')</script>SELECT * FROM users"
        sanitized = sanitize_query(malicious_input)
        
        assert "<script>" not in sanitized
        assert "alert" not in sanitized


class TestPerformanceAndCaching:
    """Test performance optimizations and caching"""
    
    @pytest.mark.asyncio
    async def test_query_caching(self):
        """Test query result caching"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        query = "Show me top 5 merchants by redemption value"
        
        # First request
        start_time = asyncio.get_event_loop().time()
        result1 = await agent.process_query(query)
        first_duration = asyncio.get_event_loop().time() - start_time
        
        # Second request (should be cached)
        start_time = asyncio.get_event_loop().time()
        result2 = await agent.process_query(query)
        second_duration = asyncio.get_event_loop().time() - start_time
        
        assert result1 == result2
        assert second_duration < first_duration  # Cached should be faster
        
    def test_concurrent_requests(self):
        """Test handling of concurrent requests"""
        from backend.main import app
        import threading
        
        client = TestClient(app)
        results = []
        
        def make_request():
            payload = {"query": "test query", "session_id": f"test-{threading.current_thread().ident}"}
            response = client.post("/analytics/query", json=payload)
            results.append(response.status_code)
            
        threads = []
        for _ in range(5):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()
            
        for thread in threads:
            thread.join()
            
        # All requests should succeed
        assert all(status == 200 for status in results)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
