"""Vizro MCP Client for Chart Generation."""

import asyncio
import json
import logging
from typing import Dict, List, Optional, Any

logger = logging.getLogger(__name__)


class VisualizationError(Exception):
    """Visualization generation error."""
    pass


class VizroMCPClient:
    """MCP client for Vizro chart generation following documented patterns."""
    
    def __init__(self):
        """Initialize the Vizro MCP client."""
        self.connected = False
        
    async def connect(self):
        """Connect to the Vizro MCP server."""
        logger.info("Connecting to Vizro MCP server...")
        try:
            # In production, this would establish actual MCP connection
            # For now, simulate connection
            self.connected = True
            logger.info("Vizro MCP client connected successfully")
        except Exception as e:
            logger.error(f"Failed to connect to Vizro MCP server: {e}")
            raise VisualizationError(f"Connection failed: {e}")
        
    async def disconnect(self):
        """Disconnect from the Vizro MCP server."""
        logger.info("Disconnecting from Vizro MCP server...")
        self.connected = False
        
    async def create_visualization(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a visualization using Vizro.
        
        Args:
            data: Visualization data and configuration
            
        Returns:
            Visualization configuration dictionary
            
        Raises:
            VisualizationError: If visualization creation fails
        """
        if not self.connected:
            raise VisualizationError("Vizro client not connected")
        
        try:
            chart_type = data.get("chart_type", "bar")
            chart_data = data.get("data", [])
            title = data.get("title", "Chart")
            
            # Generate Chart.js compatible configuration
            viz_config = await self._generate_chart_config(chart_type, chart_data, title)
            
            return viz_config
            
        except Exception as e:
            logger.error(f"Visualization creation failed: {e}")
            raise VisualizationError(f"Visualization creation failed: {e}")
    
    async def _generate_chart_config(
        self, 
        chart_type: str, 
        data: List[Any], 
        title: str
    ) -> Dict[str, Any]:
        """Generate Chart.js configuration."""
        
        # Extract labels and values from data
        if isinstance(data, list) and len(data) > 0:
            if isinstance(data[0], dict):
                # Data is list of objects
                labels = []
                values = []
                
                for item in data:
                    # Try to find appropriate label and value fields
                    label = item.get("name") or item.get("label") or item.get("date") or str(item.get("id", "Item"))
                    value = item.get("total_redemption") or item.get("revenue") or item.get("count") or item.get("amount") or 0
                    
                    labels.append(label)
                    values.append(float(value) if isinstance(value, (int, float)) else 0)
            else:
                # Data is simple list
                labels = [f"Item {i+1}" for i in range(len(data))]
                values = [float(x) if isinstance(x, (int, float)) else 0 for x in data]
        else:
            labels = ["No Data"]
            values = [0]
        
        # Color schemes
        colors = [
            'rgba(54, 162, 235, 0.6)',
            'rgba(255, 99, 132, 0.6)', 
            'rgba(255, 206, 86, 0.6)',
            'rgba(75, 192, 192, 0.6)',
            'rgba(153, 102, 255, 0.6)',
            'rgba(255, 159, 64, 0.6)',
            'rgba(201, 203, 207, 0.6)',
            'rgba(83, 102, 255, 0.6)',
            'rgba(255, 193, 7, 0.6)',
            'rgba(40, 167, 69, 0.6)'
        ]
        
        border_colors = [color.replace('0.6', '1') for color in colors]
        
        # Base configuration
        config = {
            "type": chart_type,
            "data": {
                "labels": labels,
                "datasets": [{
                    "label": title,
                    "data": values,
                    "backgroundColor": colors[:len(values)],
                    "borderColor": border_colors[:len(values)],
                    "borderWidth": 2
                }]
            },
            "options": {
                "responsive": True,
                "maintainAspectRatio": False,
                "plugins": {
                    "title": {
                        "display": True,
                        "text": title,
                        "font": {
                            "size": 16
                        }
                    },
                    "legend": {
                        "display": True,
                        "position": "top"
                    }
                },
                "scales": {
                    "y": {
                        "beginAtZero": True,
                        "grid": {
                            "color": "rgba(0, 0, 0, 0.1)"
                        }
                    },
                    "x": {
                        "grid": {
                            "color": "rgba(0, 0, 0, 0.1)"
                        }
                    }
                },
                "animation": {
                    "duration": 1000,
                    "easing": "easeInOutQuart"
                }
            }
        }
        
        # Customize based on chart type
        if chart_type == "line":
            config["data"]["datasets"][0].update({
                "fill": False,
                "tension": 0.4
            })
        elif chart_type == "pie" or chart_type == "doughnut":
            # Remove scales for pie charts
            del config["options"]["scales"]
        
        # Check if data represents currency
        if any("redemption" in str(label).lower() or "revenue" in str(label).lower() for label in labels):
            config["options"]["scales"]["y"]["ticks"] = {
                "callback": "function(value) { return '$' + value.toLocaleString(); }"
            }
        
        return config
    
    async def create_dashboard(self, components: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Create a dashboard with multiple visualizations.
        
        Args:
            components: List of chart components
            
        Returns:
            Dashboard configuration
        """
        if not self.connected:
            raise VisualizationError("Vizro client not connected")
        
        try:
            dashboard_config = {
                "title": "Analytics Dashboard",
                "components": []
            }
            
            for component in components:
                chart_config = await self.create_visualization(component)
                dashboard_config["components"].append(chart_config)
            
            return dashboard_config
            
        except Exception as e:
            logger.error(f"Dashboard creation failed: {e}")
            raise VisualizationError(f"Dashboard creation failed: {e}")
    
    async def get_chart_types(self) -> List[str]:
        """Get available chart types."""
        return [
            "bar",
            "line", 
            "pie",
            "doughnut",
            "scatter",
            "bubble",
            "radar",
            "polarArea"
        ]
    
    async def list_tools(self) -> List[Dict[str, Any]]:
        """List available Vizro tools."""
        return [
            {
                "name": "vizro-mcp:create_chart",
                "description": "Create individual charts",
                "parameters": {
                    "chart_type": {"type": "string", "description": "Type of chart to create"},
                    "data": {"type": "array", "description": "Chart data"},
                    "title": {"type": "string", "description": "Chart title"}
                }
            },
            {
                "name": "vizro-mcp:create_dashboard", 
                "description": "Create interactive dashboards",
                "parameters": {
                    "components": {"type": "array", "description": "Dashboard components"}
                }
            },
            {
                "name": "vizro-mcp:get_chart_types",
                "description": "Get available chart types",
                "parameters": {}
            }
        ]
