#!/usr/bin/env python3
"""
MCP HTTP Bridge Service

A Flask service that provides HTTP access to MCP postgres functions.
This runs in the environment where MCP functions are available.
"""

from flask import Flask, request, jsonify
import logging
import json
from typing import Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)


@app.route('/execute_sql', methods=['POST'])
def execute_sql():
    """Execute SQL query using MCP postgres toolbox."""
    try:
        data = request.get_json()
        if not data or 'sql' not in data:
            return jsonify({
                "success": False,
                "error": "Missing SQL query in request",
                "data": [],
                "count": 0
            }), 400
        
        sql = data['sql']
        logger.info(f"Executing SQL: {sql[:100]}...")
        
        # Import and use MCP postgres function
        from mcp_tenxfeedbacka import mcp_postgres_tool_execute_sql
        
        # Execute the query
        result = mcp_postgres_tool_execute_sql(sql=sql)
        
        # Convert result to standard format
        if isinstance(result, list):
            data = result
        elif hasattr(result, '__iter__') and not isinstance(result, (str, bytes)):
            data = list(result)
        else:
            data = [result] if result else []
        
        return jsonify({
            "success": True,
            "data": data,
            "count": len(data),
            "sql": sql
        })
        
    except ImportError as e:
        logger.error(f"MCP function not available: {e}")
        return jsonify({
            "success": False,
            "error": f"MCP function not available: {e}",
            "data": [],
            "count": 0
        }), 503
        
    except Exception as e:
        logger.error(f"Query execution error: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "data": [],
            "count": 0
        }), 500


@app.route('/list_tables', methods=['GET'])
def list_tables():
    """List database tables using MCP postgres toolbox."""
    try:
        table_names = request.args.get('table_names', '')
        output_format = request.args.get('output_format', 'simple')
        
        logger.info(f"Listing tables: {table_names or 'all'}")
        
        # Import and use MCP list tables function
        from mcp_tenxfeedbacka import mcp_postgres_tool_list_tables
        
        # List the tables
        result = mcp_postgres_tool_list_tables(
            table_names=table_names, 
            output_format=output_format
        )
        
        return jsonify({
            "success": True,
            "result": result,
            "table_names": table_names,
            "output_format": output_format
        })
        
    except ImportError as e:
        logger.error(f"MCP function not available: {e}")
        return jsonify({
            "success": False,
            "error": f"MCP function not available: {e}",
            "result": None
        }), 503
        
    except Exception as e:
        logger.error(f"List tables error: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "result": None
        }), 500


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    try:
        # Test MCP function availability
        from mcp_tenxfeedbacka import mcp_postgres_tool_execute_sql
        
        return jsonify({
            "status": "healthy",
            "mcp_available": True,
            "service": "mcp-bridge"
        })
        
    except ImportError:
        return jsonify({
            "status": "degraded",
            "mcp_available": False,
            "service": "mcp-bridge",
            "error": "MCP functions not available"
        }), 503


if __name__ == "__main__":
    logger.info("Starting MCP Bridge Service...")
    app.run(host='0.0.0.0', port=5000, debug=True)
