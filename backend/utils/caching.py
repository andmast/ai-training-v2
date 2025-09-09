"""Caching utilities for query results."""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class CacheManager:
    """Cache manager for query results and other data."""
    
    def __init__(self, default_ttl: int = 300):  # 5 minutes default
        """Initialize cache manager with default TTL."""
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.default_ttl = default_ttl
        
    def _generate_key(self, prefix: str, identifier: str) -> str:
        """Generate cache key."""
        return f"{prefix}:{identifier}"
        
    def _is_expired(self, entry: Dict[str, Any]) -> bool:
        """Check if cache entry is expired."""
        expires_at = entry.get("expires_at")
        if not expires_at:
            return True
        return datetime.now() > expires_at
        
    async def get(self, prefix: str, identifier: str) -> Optional[Any]:
        """Get item from cache."""
        key = self._generate_key(prefix, identifier)
        entry = self.cache.get(key)
        
        if not entry:
            return None
            
        if self._is_expired(entry):
            await self.delete(prefix, identifier)
            return None
            
        logger.debug(f"Cache hit for key: {key}")
        return entry["data"]
        
    async def set(self, prefix: str, identifier: str, data: Any, 
                 ttl: Optional[int] = None) -> None:
        """Set item in cache."""
        key = self._generate_key(prefix, identifier)
        ttl = ttl or self.default_ttl
        
        expires_at = datetime.now() + timedelta(seconds=ttl)
        
        self.cache[key] = {
            "data": data,
            "created_at": datetime.now(),
            "expires_at": expires_at
        }
        
        logger.debug(f"Cache set for key: {key}, TTL: {ttl}s")
        
    async def delete(self, prefix: str, identifier: str) -> None:
        """Delete item from cache."""
        key = self._generate_key(prefix, identifier)
        if key in self.cache:
            del self.cache[key]
            logger.debug(f"Cache deleted for key: {key}")
            
    async def clear(self, prefix: Optional[str] = None) -> None:
        """Clear cache entries."""
        if prefix:
            # Clear specific prefix
            keys_to_delete = [k for k in self.cache.keys() if k.startswith(f"{prefix}:")]
            for key in keys_to_delete:
                del self.cache[key]
            logger.info(f"Cache cleared for prefix: {prefix}")
        else:
            # Clear all
            self.cache.clear()
            logger.info("Cache cleared completely")
            
    async def cleanup_expired(self) -> None:
        """Remove expired entries from cache."""
        expired_keys = []
        for key, entry in self.cache.items():
            if self._is_expired(entry):
                expired_keys.append(key)
                
        for key in expired_keys:
            del self.cache[key]
            
        if expired_keys:
            logger.info(f"Cleaned up {len(expired_keys)} expired cache entries")
            
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total_entries = len(self.cache)
        expired_entries = sum(1 for entry in self.cache.values() if self._is_expired(entry))
        
        return {
            "total_entries": total_entries,
            "expired_entries": expired_entries,
            "active_entries": total_entries - expired_entries,
            "cache_keys": list(self.cache.keys())
        }
