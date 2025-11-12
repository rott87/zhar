#!/usr/bin/env python3
"""
Signing system for ZPM packages using ed25519.

Supports:
- Key generation (ed25519)
- Signature generation
- Signature verification
- Key management
- Trust store
"""
from __future__ import annotations

import base64
import hashlib
import json
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, asdict
import secrets


try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
    from cryptography.hazmat.primitives import serialization
    from cryptography.exceptions import InvalidSignature
    CRYPTOGRAPHY_AVAILABLE = True
except ImportError:
    CRYPTOGRAPHY_AVAILABLE = False
    Ed25519PrivateKey = None
    Ed25519PublicKey = None
    InvalidSignature = Exception


@dataclass
class KeyPair:
    """Ed25519 key pair."""
    private_key: bytes
    public_key: bytes
    
    def to_dict(self) -> Dict[str, str]:
        """Convert to dictionary."""
        return {
            "private_key": base64.b64encode(self.private_key).decode(),
            "public_key": base64.b64encode(self.public_key).decode(),
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> KeyPair:
        """Create from dictionary."""
        return cls(
            private_key=base64.b64decode(data["private_key"]),
            public_key=base64.b64decode(data["public_key"]),
        )


@dataclass
class Signature:
    """Package signature."""
    signature: str  # base64-encoded signature
    public_key: str  # base64-encoded public key
    algorithm: str = "ed25519"
    timestamp: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Signature:
        """Create from dictionary."""
        return cls(
            signature=data["signature"],
            public_key=data["public_key"],
            algorithm=data.get("algorithm", "ed25519"),
            timestamp=data.get("timestamp"),
        )


class SigningSystem:
    """Signing system for ZPM packages."""
    
    def __init__(self, key_store_path: Optional[Path] = None):
        """Initialize signing system."""
        if not CRYPTOGRAPHY_AVAILABLE:
            raise ImportError(
                "cryptography library is required for signing. "
                "Install with: pip install cryptography"
            )
        
        self.key_store_path = key_store_path or Path.home() / ".zpm" / "keys"
        self.key_store_path.mkdir(parents=True, exist_ok=True)
        
        self.private_key_path = self.key_store_path / "private_key.pem"
        self.public_key_path = self.key_store_path / "public_key.pem"
    
    def generate_key_pair(self) -> KeyPair:
        """Generate ed25519 key pair."""
        private_key = Ed25519PrivateKey.generate()
        public_key = private_key.public_key()
        
        # Serialize keys
        private_key_bytes = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )
        public_key_bytes = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
        
        return KeyPair(
            private_key=private_key_bytes,
            public_key=public_key_bytes,
        )
    
    def load_key_pair(self) -> Optional[KeyPair]:
        """Load key pair from disk."""
        if not self.private_key_path.exists() or not self.public_key_path.exists():
            return None
        
        with open(self.private_key_path, "rb") as f:
            private_key_bytes = f.read()
        
        with open(self.public_key_path, "rb") as f:
            public_key_bytes = f.read()
        
        return KeyPair(
            private_key=private_key_bytes,
            public_key=public_key_bytes,
        )
    
    def save_key_pair(self, key_pair: KeyPair) -> None:
        """Save key pair to disk."""
        with open(self.private_key_path, "wb") as f:
            f.write(key_pair.private_key)
        
        with open(self.public_key_path, "wb") as f:
            f.write(key_pair.public_key)
        
        # Set permissions (read-only for owner)
        self.private_key_path.chmod(0o600)
        self.public_key_path.chmod(0o644)
    
    def get_or_create_key_pair(self) -> KeyPair:
        """Get existing key pair or create new one."""
        key_pair = self.load_key_pair()
        if key_pair is None:
            key_pair = self.generate_key_pair()
            self.save_key_pair(key_pair)
        return key_pair
    
    def sign_data(self, data: bytes, private_key_bytes: bytes) -> str:
        """Sign data with private key."""
        private_key = serialization.load_pem_private_key(
            private_key_bytes,
            password=None,
        )
        
        if not isinstance(private_key, Ed25519PrivateKey):
            raise ValueError("Invalid private key type")
        
        signature = private_key.sign(data)
        return base64.b64encode(signature).decode()
    
    def verify_signature(self, data: bytes, signature: str, public_key_bytes: bytes) -> bool:
        """Verify signature with public key."""
        try:
            public_key = serialization.load_pem_public_key(public_key_bytes)
            
            if not isinstance(public_key, Ed25519PublicKey):
                return False
            
            signature_bytes = base64.b64decode(signature)
            public_key.verify(signature_bytes, data)
            return True
        except (InvalidSignature, ValueError, Exception):
            return False
    
    def sign_package(self, package_path: Path, key_pair: Optional[KeyPair] = None) -> Signature:
        """Sign package directory."""
        if key_pair is None:
            key_pair = self.get_or_create_key_pair()
        
        # Calculate package hash
        package_hash = self._calculate_package_hash(package_path)
        
        # Sign hash
        signature_str = self.sign_data(package_hash.encode(), key_pair.private_key)
        
        # Create signature object
        import datetime
        signature = Signature(
            signature=signature_str,
            public_key=base64.b64encode(key_pair.public_key).decode(),
            algorithm="ed25519",
            timestamp=datetime.datetime.utcnow().isoformat() + "Z",
        )
        
        return signature
    
    def verify_package(self, package_path: Path, signature: Signature) -> bool:
        """Verify package signature."""
        # Calculate package hash
        package_hash = self._calculate_package_hash(package_path)
        
        # Verify signature
        public_key_bytes = base64.b64decode(signature.public_key)
        return self.verify_signature(package_hash.encode(), signature.signature, public_key_bytes)
    
    def _calculate_package_hash(self, package_path: Path) -> str:
        """Calculate SHA256 hash of package."""
        sha256 = hashlib.sha256()
        
        # Hash all files in package
        for file_path in sorted(package_path.rglob("*")):
            if file_path.is_file():
                with open(file_path, "rb") as f:
                    sha256.update(f.read())
        
        return sha256.hexdigest()


class TrustStore:
    """Trust store for trusted public keys."""
    
    def __init__(self, trust_store_path: Optional[Path] = None):
        """Initialize trust store."""
        self.trust_store_path = trust_store_path or Path.home() / ".zpm" / "trust"
        self.trust_store_path.mkdir(parents=True, exist_ok=True)
        
        self.trusted_keys_path = self.trust_store_path / "trusted_keys.json"
        self.trusted_keys: Dict[str, Dict[str, Any]] = {}
        
        self.load_trusted_keys()
    
    def load_trusted_keys(self) -> None:
        """Load trusted keys from disk."""
        if self.trusted_keys_path.exists():
            with open(self.trusted_keys_path, "r") as f:
                self.trusted_keys = json.load(f)
        else:
            self.trusted_keys = {}
    
    def save_trusted_keys(self) -> None:
        """Save trusted keys to disk."""
        with open(self.trusted_keys_path, "w") as f:
            json.dump(self.trusted_keys, f, indent=2)
    
    def add_trusted_key(self, key_id: str, public_key: str, source: str = "manual") -> None:
        """Add trusted public key."""
        self.trusted_keys[key_id] = {
            "public_key": public_key,
            "source": source,
            "trusted": True,
        }
        self.save_trusted_keys()
    
    def remove_trusted_key(self, key_id: str) -> None:
        """Remove trusted public key."""
        if key_id in self.trusted_keys:
            del self.trusted_keys[key_id]
            self.save_trusted_keys()
    
    def is_trusted(self, public_key: str) -> bool:
        """Check if public key is trusted."""
        # Check if key is in trust store
        for key_id, key_info in self.trusted_keys.items():
            if key_info["public_key"] == public_key:
                return key_info.get("trusted", False)
        
        return False
    
    def get_trusted_keys(self) -> Dict[str, Dict[str, Any]]:
        """Get all trusted keys."""
        return self.trusted_keys.copy()

