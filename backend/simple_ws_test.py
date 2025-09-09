#!/usr/bin/env python3
"""
Simple WebSocket Test Client - Debug what's happening
"""

import asyncio
import json
import websockets
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

async def simple_test():
    """Simple WebSocket connection test."""
    uri = "ws://localhost:8000/ws"
    
    try:
        logger.info(f"Connecting to {uri}")
        async with websockets.connect(uri) as websocket:
            logger.info("✅ Connected successfully!")
            
            # Wait for any initial messages
            try:
                initial_msg = await asyncio.wait_for(websocket.recv(), timeout=2.0)
                logger.info(f"Initial message: {initial_msg}")
            except asyncio.TimeoutError:
                logger.info("No initial message received")
            
            # Send a simple ping first
            ping_msg = {
                "id": "ping_001",
                "type": "PING",
                "sessionId": "test_session",
                "timestamp": "2025-09-05T20:55:00Z"
            }
            
            logger.info("Sending PING...")
            await websocket.send(json.dumps(ping_msg))
            
            # Wait for pong response
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                logger.info(f"PING Response: {response}")
            except asyncio.TimeoutError:
                logger.warning("No PONG response received")
                
            # Send query
            query_msg = {
                "id": "query_001",
                "type": "QUERY_REQUEST",
                "query": "Show me top 5 merchants",
                "sessionId": "test_session",
                "timestamp": "2025-09-05T20:55:00Z"
            }
            
            logger.info("Sending QUERY_REQUEST...")
            await websocket.send(json.dumps(query_msg))
            
            # Wait for multiple responses
            for i in range(3):
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=10.0)
                    logger.info(f"Response {i+1}: {response}")
                except asyncio.TimeoutError:
                    logger.warning(f"Timeout waiting for response {i+1}")
                    break
                    
    except Exception as e:
        logger.error(f"Test failed: {e}")

if __name__ == "__main__":
    asyncio.run(simple_test())
