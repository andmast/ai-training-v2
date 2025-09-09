"""
ReAct Agent Test Suite - Initial Failing Tests
Testing the core AI agent orchestration logic

Tests cover:
- Agent initialization and configuration
- Natural language query processing
- MCP client orchestration
- Decision-making logic
- Error handling and edge cases
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
import json


class TestReActAgentInitialization:
    """Test ReAct agent setup and configuration"""
    
    def test_agent_creation(self):
        """Test agent can be created with default configuration"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        assert agent is not None
        assert hasattr(agent, 'mcp_clients')
        assert hasattr(agent, 'query_cache')
        assert hasattr(agent, 'session_manager')
        
    def test_agent_with_custom_config(self):
        """Test agent creation with custom configuration"""
        from backend.agents.react_agent import ReActAgent
        
        config = {
            "max_iterations": 10,
            "enable_cache": True,
            "timeout": 30
        }
        
        agent = ReActAgent(config=config)
        assert agent.config["max_iterations"] == 10
        assert agent.config["enable_cache"] is True
        assert agent.config["timeout"] == 30
        
    def test_mcp_clients_initialization(self):
        """Test MCP clients are properly initialized"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        assert "database" in agent.mcp_clients
        assert "llm_sandbox" in agent.mcp_clients
        assert agent.mcp_clients["database"] is not None
        assert agent.mcp_clients["llm_sandbox"] is not None


class TestQueryProcessing:
    """Test natural language query processing"""
    
    @pytest.mark.asyncio
    async def test_simple_query_processing(self):
        """Test processing of simple analytical query"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        query = "How many merchants do we have?"
        session_id = "test-session-1"
        
        result = await agent.process_query(query, session_id)
        
        assert result is not None
        assert "thought" in result
        assert "action" in result
        assert "observation" in result
        assert "final_answer" in result
        
    @pytest.mark.asyncio
    async def test_complex_query_processing(self):
        """Test processing of complex multi-step query"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        query = "Show me top 5 merchants by redemption value this month and create a bar chart"
        session_id = "test-session-2"
        
        result = await agent.process_query(query, session_id)
        
        assert result is not None
        assert "ui_components" in result
        assert "chart_config" in result["ui_components"]
        assert result["ui_components"]["chart_config"]["type"] in ["bar", "column"]
        
    @pytest.mark.asyncio
    async def test_query_with_filters(self):
        """Test query processing with temporal and categorical filters"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        query = "Show me redemptions for Apple merchants in the last 30 days"
        session_id = "test-session-3"
        
        result = await agent.process_query(query, session_id)
        
        assert result is not None
        assert "WHERE" in result["action"]["sql_query"] or "filter" in str(result).lower()


class TestReActLoop:
    """Test the Reasoning and Acting loop implementation"""
    
    @pytest.mark.asyncio
    async def test_thought_generation(self):
        """Test agent generates appropriate thoughts"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        query = "What is the average redemption value?"
        
        thought = await agent._generate_thought(query, [])
        
        assert thought is not None
        assert isinstance(thought, str)
        assert len(thought) > 0
        
    @pytest.mark.asyncio
    async def test_action_selection(self):
        """Test agent selects appropriate actions"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        thought = "I need to query the database to get redemption data"
        
        action = await agent._select_action(thought)
        
        assert action is not None
        assert "tool" in action
        assert action["tool"] in ["db-query", "db-schema", "chart-generate"]
        
    @pytest.mark.asyncio
    async def test_observation_processing(self):
        """Test agent processes observations correctly"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        action = {"tool": "db-query", "query": "SELECT COUNT(*) FROM merchants"}
        
        observation = await agent._execute_action(action)
        
        assert observation is not None
        assert "result" in observation or "error" in observation
        
    @pytest.mark.asyncio
    async def test_max_iterations_limit(self):
        """Test agent respects maximum iteration limit"""
        from backend.agents.react_agent import ReActAgent
        
        config = {"max_iterations": 2}
        agent = ReActAgent(config=config)
        
        # Mock infinite loop scenario
        with patch.object(agent, '_needs_more_iterations', return_value=True):
            query = "Complex query requiring many steps"
            result = await agent.process_query(query)
            
            assert result["iterations"] <= 2


class TestMCPIntegration:
    """Test integration with MCP clients"""
    
    @pytest.mark.asyncio
    async def test_database_query_execution(self):
        """Test database query execution through MCP"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        
        # Mock database response
        with patch.object(agent.mcp_clients["database"], "execute_query", 
                         new_callable=AsyncMock) as mock_db:
            mock_db.return_value = {"data": [{"count": 42}]}
            
            action = {"tool": "db-query", "query": "SELECT COUNT(*) FROM merchants"}
            result = await agent._execute_action(action)
            
            assert result["result"]["data"] == [{"count": 42}]
            mock_db.assert_called_once()
            
    @pytest.mark.asyncio
    async def test_schema_retrieval(self):
        """Test database schema retrieval"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        
        with patch.object(agent.mcp_clients["database"], "get_schema",
                         new_callable=AsyncMock) as mock_schema:
            mock_schema.return_value = {
                "tables": ["merchants", "users", "redemptions"]
            }
            
            action = {"tool": "db-schema"}
            result = await agent._execute_action(action)
            
            assert "merchants" in result["result"]["tables"]
            mock_schema.assert_called_once()
            
    @pytest.mark.asyncio
    async def test_chart_generation(self):
        """Test chart generation through LLM sandbox MCP"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        
        with patch.object(agent.mcp_clients["llm_sandbox"], "generate_chart",
                         new_callable=AsyncMock) as mock_chart:
            mock_chart.return_value = {
                "type": "bar",
                "data": {"labels": ["A", "B"], "datasets": []}
            }
            
            data = [{"name": "A", "value": 10}, {"name": "B", "value": 20}]
            action = {"tool": "chart-generate", "data": data, "chart_type": "bar"}
            result = await agent._execute_action(action)
            
            assert result["result"]["type"] == "bar"
            mock_chart.assert_called_once()


class TestErrorHandling:
    """Test error handling and recovery"""
    
    @pytest.mark.asyncio
    async def test_database_connection_error(self):
        """Test handling of database connection errors"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        
        with patch.object(agent.mcp_clients["database"], "execute_query",
                         side_effect=Exception("Connection timeout")):
            
            action = {"tool": "db-query", "query": "SELECT * FROM merchants"}
            result = await agent._execute_action(action)
            
            assert "error" in result
            assert "Connection timeout" in result["error"]
            
    @pytest.mark.asyncio
    async def test_invalid_sql_handling(self):
        """Test handling of invalid SQL queries"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        
        with patch.object(agent.mcp_clients["database"], "execute_query",
                         side_effect=Exception("SQL syntax error")):
            
            action = {"tool": "db-query", "query": "INVALID SQL"}
            result = await agent._execute_action(action)
            
            assert "error" in result
            assert "syntax" in result["error"].lower()
            
    @pytest.mark.asyncio
    async def test_timeout_handling(self):
        """Test query timeout handling"""
        from backend.agents.react_agent import ReActAgent
        
        config = {"timeout": 0.1}  # Very short timeout
        agent = ReActAgent(config=config)
        
        async def slow_query(*args, **kwargs):
            await asyncio.sleep(0.2)  # Longer than timeout
            return {"data": []}
            
        with patch.object(agent.mcp_clients["database"], "execute_query", 
                         side_effect=slow_query):
            
            query = "SELECT * FROM large_table"
            result = await agent.process_query(query)
            
            assert "timeout" in result["error"].lower()


class TestCaching:
    """Test query caching functionality"""
    
    @pytest.mark.asyncio
    async def test_cache_hit(self):
        """Test cache hit for repeated queries"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        query = "SELECT COUNT(*) FROM merchants"
        session_id = "test-cache"
        
        # First call
        result1 = await agent.process_query(query, session_id)
        
        # Second call should hit cache
        with patch.object(agent.mcp_clients["database"], "execute_query") as mock_db:
            result2 = await agent.process_query(query, session_id)
            
            # Database should not be called on cache hit
            mock_db.assert_not_called()
            assert result1 == result2
            
    @pytest.mark.asyncio
    async def test_cache_invalidation(self):
        """Test cache invalidation strategies"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        query = "SELECT COUNT(*) FROM merchants"
        session_id = "test-invalidation"
        
        # Cache a result
        await agent.process_query(query, session_id)
        
        # Invalidate cache
        agent.invalidate_cache(session_id)
        
        # Next call should miss cache
        with patch.object(agent.mcp_clients["database"], "execute_query",
                         new_callable=AsyncMock) as mock_db:
            mock_db.return_value = {"data": [{"count": 50}]}
            
            result = await agent.process_query(query, session_id)
            mock_db.assert_called_once()


class TestSessionManagement:
    """Test session management functionality"""
    
    def test_session_creation(self):
        """Test new session creation"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        session_id = "new-session"
        
        session = agent.get_session(session_id)
        assert session is not None
        assert session["id"] == session_id
        assert "created_at" in session
        assert "query_history" in session
        
    def test_session_persistence(self):
        """Test session data persistence"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        session_id = "persistent-session"
        
        # Add data to session
        agent.add_to_session_history(session_id, "test query", {"result": "test"})
        
        # Retrieve session
        session = agent.get_session(session_id)
        assert len(session["query_history"]) == 1
        assert session["query_history"][0]["query"] == "test query"
        
    def test_session_cleanup(self):
        """Test session cleanup and memory management"""
        from backend.agents.react_agent import ReActAgent
        
        agent = ReActAgent()
        
        # Create multiple sessions
        for i in range(100):
            session_id = f"session-{i}"
            agent.get_session(session_id)
            
        # Should implement cleanup for old sessions
        agent.cleanup_old_sessions()
        
        # Verify cleanup occurred
        assert len(agent.session_manager.active_sessions) < 100


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
