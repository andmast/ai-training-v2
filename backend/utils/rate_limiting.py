"""Rate limiting utilities for API endpoints."""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class RateLimiter:
    """Rate limiter for API endpoints."""
    
    def __init__(self, requests_per_minute: int = 60):
        """Initialize rate limiter."""
        self.requests_per_minute = requests_per_minute
        self.requests: Dict[str, list] = {}
        
    def _clean_old_requests(self, client_id: str) -> None:
        """Remove requests older than 1 minute."""
        if client_id not in self.requests:
            return
            
        cutoff_time = datetime.now() - timedelta(minutes=1)
        self.requests[client_id] = [
            req_time for req_time in self.requests[client_id]
            if req_time > cutoff_time
        ]
        
    async def is_allowed(self, client_id: str) -> bool:
        """Check if request is allowed for client."""
        self._clean_old_requests(client_id)
        
        if client_id not in self.requests:
            self.requests[client_id] = []
            
        current_requests = len(self.requests[client_id])
        
        if current_requests >= self.requests_per_minute:
            logger.warning(f"Rate limit exceeded for client: {client_id}")
            return False
            
        # Add current request
        self.requests[client_id].append(datetime.now())
        return True
        
    async def get_remaining_requests(self, client_id: str) -> int:
        """Get remaining requests for client."""
        self._clean_old_requests(client_id)
        
        if client_id not in self.requests:
            return self.requests_per_minute
            
        current_requests = len(self.requests[client_id])
        return max(0, self.requests_per_minute - current_requests)
        
    async def reset_client(self, client_id: str) -> None:
        """Reset rate limit for specific client."""
        if client_id in self.requests:
            del self.requests[client_id]
            logger.info(f"Rate limit reset for client: {client_id}")
            
    async def get_stats(self) -> Dict[str, int]:
        """Get rate limiting statistics."""
        total_clients = len(self.requests)
        total_active_requests = sum(len(reqs) for reqs in self.requests.values())
        
        return {
            "total_clients": total_clients,
            "total_active_requests": total_active_requests,
            "requests_per_minute_limit": self.requests_per_minute
        }
