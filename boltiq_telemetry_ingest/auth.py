"""API Key authentication middleware for telemetry ingest."""

import os
import hashlib
import hmac
import time
from typing import Optional, Set
from dataclasses import dataclass


@dataclass
class APIKey:
    """Represents a valid API key."""
    key_hash: str
    name: str
    permissions: Set[str]
    created_at: float
    expires_at: Optional[float] = None

    def is_valid(self) -> bool:
        """Check if the key is still valid (not expired)."""
        if self.expires_at is None:
            return True
        return time.time() < self.expires_at

    def has_permission(self, permission: str) -> bool:
        """Check if the key has a specific permission."""
        return permission in self.permissions


class AuthManager:
    """Manages API key authentication."""

    def __init__(self):
        self.keys: dict[str, APIKey] = {}
        self._load_keys_from_env()

    def _load_keys_from_env(self) -> None:
        """Load API keys from environment variables.
        
        Expected format:
        BOLTIQ_API_KEYS=key1:name1:perm1,perm2|key2:name2:perm3
        """
        keys_str = os.getenv("BOLTIQ_API_KEYS", "")
        if not keys_str:
            return

        for key_spec in keys_str.split("|"):
            parts = key_spec.split(":")
            if len(parts) >= 3:
                key, name, perms = parts[0], parts[1], parts[2]
                permissions = set(perms.split(","))
                key_hash = self._hash_key(key)
                self.keys[key_hash] = APIKey(
                    key_hash=key_hash,
                    name=name,
                    permissions=permissions,
                    created_at=time.time()
                )

    def _hash_key(self, key: str) -> str:
        """Hash an API key for storage."""
        return hashlib.sha256(key.encode()).hexdigest()

    def verify_key(self, key: str, required_permission: str = "ingest") -> bool:
        """Verify an API key and check permission."""
        key_hash = self._hash_key(key)
        api_key = self.keys.get(key_hash)
        
        if api_key is None:
            return False
        
        if not api_key.is_valid():
            return False
        
        return api_key.has_permission(required_permission)

    def add_key(self, key: str, name: str, permissions: Set[str], expires_at: Optional[float] = None) -> None:
        """Add a new API key (for programmatic use)."""
        key_hash = self._hash_key(key)
        self.keys[key_hash] = APIKey(
            key_hash=key_hash,
            name=name,
            permissions=permissions,
            created_at=time.time(),
            expires_at=expires_at
        )


# Global auth manager instance
auth_manager = AuthManager()


def require_auth(permission: str = "ingest"):
    """Decorator to require API key authentication."""
    def decorator(func):
        def wrapper(*args, **kwargs):
            # In a real server, this would check headers
            # For CLI, we'll check env var
            api_key = os.getenv("BOLTIQ_API_KEY")
            if not api_key:
                raise PermissionError("API key required. Set BOLTIQ_API_KEY environment variable.")
            
            if not auth_manager.verify_key(api_key, permission):
                raise PermissionError("Invalid or expired API key, or insufficient permissions.")
            
            return func(*args, **kwargs)
        return wrapper
    return decorator
