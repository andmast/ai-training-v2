#!/usr/bin/env python3
"""
Test backward compatibility for simplified message format
"""

import asyncio
import json
import websockets
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_simplified_format():
    """Test the simplified message format."""
    uri = "ws://localhost:8000/ws"
    
    try:
        logger.info(f"Connecting to {uri}")
        async with websockets.connect(uri) as websocket:
            logger.info("✅ Connected successfully!")
            
            # Wait for connection message
            try:
                initial_msg = await asyncio.wait_for(websocket.recv(), timeout=2.0)
                logger.info(f"Initial message: {initial_msg}")
            except asyncio.TimeoutError:
                logger.info("No initial message received")
            
            # Test simplified format (like your frontend sends)
            simple_msg = {
                "type": "query",
                "query": "test query",
                "timestamp": 1757106747707  # Unix timestamp
            }
            
            logger.info("Sending simplified query format...")
            await websocket.send(json.dumps(simple_msg))
            
            # Wait for responses
            for i in range(3):
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=10.0)
                    logger.info(f"Response {i+1}: {response[:200]}...")
                except asyncio.TimeoutError:
                    logger.warning(f"Timeout waiting for response {i+1}")
                    break
                    
    except Exception as e:
        logger.error(f"Test failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_simplified_format())
