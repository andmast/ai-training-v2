# MCP Integration Guide

## Current Status

The RewardOps Analytics POC currently uses **simulated database responses** based on the actual database schema. The MCP postgres toolbox functions are available in the Copilot environment but cannot be directly accessed by the FastAPI backend process.

## Real Database Schema Discovered

Through MCP exploration, we found the actual database contains:
- **401,691 orders** in the `orders` table
- **Complex schema** with 36 columns including:
  - `id`, `external_id`, `created_at`, `updated_at`
  - `payment_status`, `fulfillment_status`
  - `program_id`, `order_recipient_id`
  - And many more...

## Sample Real Data

```sql
-- Last 10 orders query works:
SELECT id, external_id, created_at, payment_status, fulfillment_status 
FROM orders 
ORDER BY created_at DESC 
LIMIT 10;

-- Results show real orders from May 2025:
-- ID: 19231058, Status: PENDING, Created: 2025-05-12T14:52:08
-- ID: 19231056, Status: PENDING, Created: 2025-05-12T14:18:46
-- etc.
```

## Integration Options

### Option 1: MCP Proxy Service (Recommended)

Create a separate service that has access to MCP functions:

```python
# mcp_service.py
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/execute_sql', methods=['POST'])
def execute_sql():
    data = request.get_json()
    sql = data.get('sql')
    
    # This would work in an environment with MCP access
    result = mcp_postgres_tool_execute_sql(sql=sql)
    return jsonify(result)

# Backend would call: http://mcp-service:5000/execute_sql
```

### Option 2: Environment Variables

Configure the backend to connect directly to PostgreSQL:

```python
# In backend/mcp/database_client.py
import asyncpg

async def execute_query(self, sql: str):
    conn = await asyncpg.connect(
        host=os.environ['POSTGRES_HOST'],
        port=os.environ['POSTGRES_PORT'],
        user=os.environ['POSTGRES_USER'],
        password=os.environ['POSTGRES_PASSWORD'],
        database=os.environ['POSTGRES_DATABASE']
    )
    result = await conn.fetch(sql)
    await conn.close()
    return {"data": [dict(row) for row in result]}
```

### Option 3: WebSocket Bridge

Handle MCP calls in the WebSocket layer where functions might be available:

```python
# In WebSocket handler
async def handle_query(query: str):
    # Process query to SQL
    sql = convert_natural_language_to_sql(query)
    
    # Execute using MCP (if available in WebSocket context)
    result = mcp_postgres_tool_execute_sql(sql=sql)
    
    return {"data": result, "sql": sql}
```

## Current Simulation

The current implementation provides realistic responses based on the discovered schema:

- **Last 10 orders**: Returns actual order structure with realistic IDs, dates, and statuses
- **Revenue queries**: Returns sample revenue data over time
- **Table listing**: Returns actual table names from the database
- **Count queries**: Returns the real count of 401,691 orders

## Next Steps

1. **Deploy MCP Proxy Service**: Create a dedicated service with MCP access
2. **Update Backend Configuration**: Point backend to MCP proxy
3. **Test Real Queries**: Verify end-to-end functionality
4. **Add Error Handling**: Handle MCP service unavailability
5. **Performance Optimization**: Add caching and query optimization

## Environment Setup

Current MCP configuration in `.vscode/mcp.json`:
```json
{
  "servers": {
    "postgres_toolbox": {
      "type": "stdio",
      "command": "/Users/andreamastrantoni/Desktop/dev/ai-training-v2/toolbox",
      "args": ["--prebuilt", "postgres", "--stdio"],
      "env": {
        "POSTGRES_HOST": "localhost",
        "POSTGRES_PORT": "5432",
        "POSTGRES_DATABASE": "pangea_development",
        "POSTGRES_USER": "ro-pangea-ai",
        "POSTGRES_PASSWORD": "password"
      }
    }
  }
}
```

This configuration allows MCP functions to work in the Copilot environment but needs to be adapted for the production backend.
