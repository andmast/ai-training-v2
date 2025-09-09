#!/usr/bin/env python3
"""
WebSocket Test Client for Analytics POC

Test the WebSocket endpoint with MCP bridge functionality.
"""

import asyncio
import json
import websockets
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_websocket_query():
    """Test analytics query via WebSocket."""
    uri = "ws://localhost:8000/ws"
    
    try:
        async with websockets.connect(uri) as websocket:
            logger.info("Connected to WebSocket")
            
            # Send test query
            query_message = {
                "id": "test_001",
                "type": "QUERY_REQUEST",
                "query": "Top 5 merchants by redemption value",
                "sessionId": "test_session_ws",
                "timestamp": "2025-09-05T20:40:00Z",
                "preferences": {
                    "format": "json",
                    "includeVisualization": True
                }
            }
            
            logger.info(f"Sending query: {query_message['query']}")
            await websocket.send(json.dumps(query_message))
            
            # Receive and process responses
            response_count = 0
            max_responses = 5  # Limit responses to avoid infinite loop
            
            while response_count < max_responses:
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=10.0)
                    response_data = json.loads(response)
                    
                    logger.info(f"Received response {response_count + 1}:")
                    logger.info(f"Type: {response_data.get('type', 'Unknown')}")
                    logger.info(f"Message: {response_data.get('message', 'No message')}")
                    
                    if response_data.get("type") == "SUCCESS":
                        logger.info("SUCCESS response received!")
                        result = response_data.get("result", {})
                        data = result.get("data", [])
                        logger.info(f"Data rows: {len(data)}")
                        if data:
                            logger.info(f"First row: {data[0]}")
                        break
                    elif response_data.get("type") == "ERROR":
                        logger.error(f"ERROR response: {response_data.get('message')}")
                        break
                    
                    response_count += 1
                    
                except asyncio.TimeoutError:
                    logger.warning("Timeout waiting for response")
                    break
                except json.JSONDecodeError as e:
                    logger.error(f"JSON decode error: {e}")
                    break
            
            logger.info("WebSocket test completed")
            
    except Exception as e:
        logger.error(f"WebSocket test failed: {e}")


async def main():
    """Main test function."""
    logger.info("Starting WebSocket test...")
    await test_websocket_query()


if __name__ == "__main__":
    asyncio.run(main())
