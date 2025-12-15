#!/usr/bin/env python3
"""
Registry Authentication System.

Provides:
- JWT token authentication
- API key authentication
- User management
- Permission system
"""
from __future__ import annotations

import json
import hashlib
import secrets
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, Optional, List
from functools import wraps

try:
    import jwt
    JWT_AVAILABLE = True
except ImportError:
    JWT_AVAILABLE = False
    jwt = None


class AuthError(Exception):
    """Authentication error."""
    pass


class User:
    """Registry user."""
    
    def __init__(
        self,
        username: str,
        email: str,
        password_hash: Optional[str] = None,
        api_key: Optional[str] = None,
        public_key: Optional[str] = None,
        permissions: Optional[List[str]] = None,
        created_at: Optional[str] = None,
    ):
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.api_key = api_key
        self.public_key = public_key
        self.permissions = permissions or ["read", "publish"]
        self.created_at = created_at or datetime.utcnow().isoformat() + "Z"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "username": self.username,
            "email": self.email,
            "api_key": self.api_key,
            "public_key": self.public_key,
            "permissions": self.permissions,
            "created_at": self.created_at,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "User":
        """Create from dictionary."""
        return cls(
            username=data["username"],
            email=data["email"],
            password_hash=data.get("password_hash"),
            api_key=data.get("api_key"),
            public_key=data.get("public_key"),
            permissions=data.get("permissions", ["read", "publish"]),
            created_at=data.get("created_at"),
        )


class AuthManager:
    """Authentication manager."""
    
    def __init__(self, auth_dir: Optional[Path] = None, secret_key: Optional[str] = None):
        """Initialize auth manager."""
        self.auth_dir = auth_dir or Path("registry") / "auth"
        self.auth_dir.mkdir(parents=True, exist_ok=True)
        
        self.users_file = self.auth_dir / "users.json"
        self.api_keys_file = self.auth_dir / "api_keys.json"
        
        # Secret key for JWT (should be set via environment variable in production)
        self.secret_key = secret_key or secrets.token_urlsafe(32)
        
        # Load users
        self.users: Dict[str, User] = {}
        self.load_users()
    
    def load_users(self) -> None:
        """Load users from disk."""
        if self.users_file.exists():
            with open(self.users_file, "r") as f:
                data = json.load(f)
                for username, user_data in data.items():
                    self.users[username] = User.from_dict(user_data)
    
    def save_users(self) -> None:
        """Save users to disk."""
        data = {
            username: {
                k: v for k, v in user.to_dict().items()
                if k != "password_hash"  # Don't save password hash in users file
            }
            for username, user in self.users.items()
        }
        with open(self.users_file, "w") as f:
            json.dump(data, f, indent=2)
    
    def hash_password(self, password: str) -> str:
        """Hash password using SHA-256 (simple, for demo - use bcrypt/argon2 in production)."""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def create_user(
        self,
        username: str,
        email: str,
        password: str,
        public_key: Optional[str] = None,
        permissions: Optional[List[str]] = None,
    ) -> User:
        """Create new user."""
        if username in self.users:
            raise AuthError(f"User {username} already exists")
        
        password_hash = self.hash_password(password)
        api_key = secrets.token_urlsafe(32)
        
        user = User(
            username=username,
            email=email,
            password_hash=password_hash,
            api_key=api_key,
            public_key=public_key,
            permissions=permissions or ["read", "publish"],
        )
        
        self.users[username] = user
        self.save_users()
        
        return user
    
    def authenticate_password(self, username: str, password: str) -> Optional[User]:
        """Authenticate user with password."""
        if username not in self.users:
            return None
        
        user = self.users[username]
        password_hash = self.hash_password(password)
        
        if user.password_hash != password_hash:
            return None
        
        return user
    
    def authenticate_api_key(self, api_key: str) -> Optional[User]:
        """Authenticate user with API key."""
        for user in self.users.values():
            if user.api_key == api_key:
                return user
        return None
    
    def generate_jwt_token(self, user: User, expires_in: int = 3600) -> str:
        """Generate JWT token for user."""
        if not JWT_AVAILABLE:
            raise AuthError("JWT library not available. Install with: pip install PyJWT")
        
        payload = {
            "username": user.username,
            "email": user.email,
            "permissions": user.permissions,
            "exp": datetime.utcnow() + timedelta(seconds=expires_in),
            "iat": datetime.utcnow(),
        }
        
        return jwt.encode(payload, self.secret_key, algorithm="HS256")
    
    def verify_jwt_token(self, token: str) -> Optional[User]:
        """Verify JWT token and return user."""
        if not JWT_AVAILABLE:
            return None
        
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=["HS256"])
            username = payload.get("username")
            
            if username and username in self.users:
                return self.users[username]
        except jwt.ExpiredSignatureError:
            raise AuthError("Token expired")
        except jwt.InvalidTokenError:
            raise AuthError("Invalid token")
        
        return None
    
    def get_user(self, username: str) -> Optional[User]:
        """Get user by username."""
        return self.users.get(username)
    
    def update_user_permissions(self, username: str, permissions: List[str]) -> None:
        """Update user permissions."""
        if username not in self.users:
            raise AuthError(f"User {username} not found")
        
        self.users[username].permissions = permissions
        self.save_users()
    
    def has_permission(self, user: Optional[User], permission: str) -> bool:
        """Check if user has permission."""
        if not user:
            return False
        
        return permission in user.permissions or "admin" in user.permissions


def require_auth(permission: str = "read"):
    """Decorator to require authentication."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            from flask import request, jsonify
            
            # Get auth manager from app context or global
            auth_manager = getattr(func, "__auth_manager__", None)
            if not auth_manager:
                # Try to get from Flask app
                from flask import current_app
                auth_manager = getattr(current_app, "auth_manager", None)
            
            if not auth_manager:
                return jsonify({"success": False, "error": "Auth not configured"}), 500
            
            # Get token from header
            auth_header = request.headers.get("Authorization", "")
            if not auth_header:
                return jsonify({"success": False, "error": "Missing Authorization header"}), 401
            
            # Parse token
            if auth_header.startswith("Bearer "):
                token = auth_header[7:]
                try:
                    user = auth_manager.verify_jwt_token(token)
                except AuthError as e:
                    return jsonify({"success": False, "error": str(e)}), 401
            elif auth_header.startswith("ApiKey "):
                api_key = auth_header[7:]
                user = auth_manager.authenticate_api_key(api_key)
            else:
                return jsonify({"success": False, "error": "Invalid Authorization header"}), 401
            
            if not user:
                return jsonify({"success": False, "error": "Invalid credentials"}), 401
            
            # Check permission
            if not auth_manager.has_permission(user, permission):
                return jsonify({"success": False, "error": "Insufficient permissions"}), 403
            
            # Add user to kwargs
            kwargs["user"] = user
            return func(*args, **kwargs)
        
        return wrapper
    return decorator

