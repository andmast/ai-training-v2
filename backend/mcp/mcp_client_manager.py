"""
MCP Client Manager - Manages multiple MCP client connections.

Following the MCP Integration Guide patterns for proper client management.
"""

import asyncio
import json
import logging
from typing import Dict, Any, Optional, List
from pathlib import Path
import os

logger = logging.getLogger(__name__)


class MCPClientManager:
    """Manages multiple MCP client connections following documented patterns."""
    
    def __init__(self):
        self.clients: Dict[str, Any] = {}
        self.config_path = Path(__file__).parent.parent / "mcp_servers" / "mcp_config.json"
        self.initialized = False
    
    async def initialize(self) -> None:
        """Initialize all MCP clients."""
        try:
            if not self.config_path.exists():
                logger.warning(f"MCP config file not found at {self.config_path}")
                await self._create_default_config()
            
            with open(self.config_path, 'r') as f:
                config = json.load(f)
            
            for server_name, server_config in config.get("mcpServers", {}).items():
                await self._create_client(server_name, server_config)
            
            self.initialized = True
            logger.info(f"Initialized {len(self.clients)} MCP clients")
        except Exception as e:
            logger.error(f"Failed to initialize MCP clients: {e}")
            # Don't raise - allow system to work with fallbacks
            self.initialized = False
    
    async def _create_client(self, server_name: str, server_config: Dict[str, Any]) -> None:
        """Create a single MCP client."""
        try:
            # For now, create mock clients that match the expected interface
            # In production, this would use actual MCP protocol connections
            
            if server_name == "database":
                from .database_client import DatabaseMCPClient
                client = DatabaseMCPClient(server_config.get("connectionString"))
                await client.connect()
                self.clients[server_name] = client
                logger.info(f"Created database MCP client: {server_name}")
            
            elif server_name == "vizro":
                from .vizro_client import VizroMCPClient
                client = VizroMCPClient()
                await client.connect()
                self.clients[server_name] = client
                logger.info(f"Created vizro MCP client: {server_name}")
            
            else:
                logger.warning(f"Unknown MCP server type: {server_name}")
                
        except Exception as e:
            logger.error(f"Failed to create MCP client '{server_name}': {e}")
            # Continue with other clients
    
    async def _create_default_config(self) -> None:
        """Create default MCP configuration."""
        os.makedirs(self.config_path.parent, exist_ok=True)
        
        default_config = {
            "mcpServers": {
                "database": {
                    "command": "npx",
                    "args": ["@modelcontextprotocol/server-postgres"],
                    "env": {
                        "POSTGRES_CONNECTION_STRING": os.getenv(
                            "DATABASE_URL", 
                            "postgresql://ro-pangea@localhost:5432/pangea_development"
                        )
                    },
                    "connectionString": os.getenv(
                        "DATABASE_URL", 
                        "postgresql://ro-pangea@localhost:5432/pangea_development"
                    )
                },
                "vizro": {
                    "command": "python",
                    "args": ["-m", "vizro_mcp"],
                    "env": {}
                }
            }
        }
        
        with open(self.config_path, 'w') as f:
            json.dump(default_config, f, indent=2)
        
        logger.info(f"Created default MCP config at {self.config_path}")
    
    async def call_tool(
        self, 
        server_name: str, 
        tool_name: str, 
        arguments: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Call a tool on a specific MCP server.
        
        Args:
            server_name: Name of the MCP server
            tool_name: Name of the tool to call
            arguments: Arguments to pass to the tool
            
        Returns:
            Tool result dictionary
        """
        if not self.initialized:
            logger.warning("MCP clients not initialized, attempting to initialize...")
            await self.initialize()
        
        if server_name not in self.clients:
            error_msg = f"MCP server '{server_name}' not available"
            logger.error(error_msg)
            return {"error": error_msg}
        
        try:
            client = self.clients[server_name]
            
            # Call the appropriate method based on tool name
            if tool_name == "db-toolbox:execute_query":
                result = await client.execute_query(arguments.get("sql", ""))
                return {"content": [{"text": result}]}
            
            elif tool_name == "db-toolbox:get_schema":
                result = await client.get_schema(arguments.get("table"))
                return {"content": [{"text": result}]}
            
            elif tool_name == "db-toolbox:list_tables":
                result = await client.list_tables()
                return {"content": [{"text": result}]}
            
            elif tool_name.startswith("vizro-mcp:"):
                # Handle vizro tools
                result = await client.create_visualization(arguments)
                return {"content": [{"text": result}]}
            
            else:
                error_msg = f"Unknown tool: {tool_name}"
                logger.error(error_msg)
                return {"error": error_msg}
                
        except Exception as e:
            error_msg = f"Error calling tool '{tool_name}' on server '{server_name}': {e}"
            logger.error(error_msg)
            return {"error": error_msg}
    
    async def list_tools(self, server_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """List available tools for a server or all servers."""
        tools = []
        
        servers_to_check = [server_name] if server_name else self.clients.keys()
        
        for server in servers_to_check:
            if server in self.clients:
                try:
                    client = self.clients[server]
                    server_tools = await client.list_tools()
                    tools.extend(server_tools)
                except Exception as e:
                    logger.error(f"Error listing tools for server '{server}': {e}")
        
        return tools
    
    async def get_server_status(self) -> Dict[str, str]:
        """Get status of all MCP servers."""
        status = {}
        
        for server_name, client in self.clients.items():
            try:
                if hasattr(client, 'connected') and client.connected:
                    status[server_name] = "connected"
                else:
                    status[server_name] = "disconnected"
            except Exception as e:
                status[server_name] = f"error: {e}"
        
        return status
    
    async def disconnect_all(self) -> None:
        """Disconnect all MCP clients."""
        for server_name, client in self.clients.items():
            try:
                if hasattr(client, 'disconnect'):
                    await client.disconnect()
                logger.info(f"Disconnected MCP client: {server_name}")
            except Exception as e:
                logger.error(f"Error disconnecting client '{server_name}': {e}")
        
        self.clients.clear()
        self.initialized = False


# Global MCP manager instance
mcp_manager = MCPClientManager()
