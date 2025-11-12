#!/usr/bin/env python3
"""
Lock file management for ZPM packages.

Supports:
- Lock file generation
- Lock file parsing
- Lock file validation
- Dependency locking
"""
from __future__ import annotations

import json
import hashlib
from pathlib import Path
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field, asdict
from datetime import datetime

from .semver import Semver, parse_version
from .resolution import Package, ResolutionResult


@dataclass
class LockedPackage:
    """Locked package in lock file."""
    name: str
    version: str
    source: str
    path: Optional[str] = None
    hash: Optional[str] = None
    signature: Optional[str] = None
    dependencies: Dict[str, str] = field(default_factory=dict)  # name -> version
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "name": self.name,
            "version": self.version,
            "source": self.source,
            "path": self.path,
            "hash": self.hash,
            "signature": self.signature,
            "dependencies": self.dependencies,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> LockedPackage:
        """Create from dictionary."""
        return cls(
            name=data["name"],
            version=data["version"],
            source=data.get("source", "registry"),
            path=data.get("path"),
            hash=data.get("hash"),
            signature=data.get("signature"),
            dependencies=data.get("dependencies", {}),
        )


@dataclass
class LockFile:
    """ZPM lock file."""
    version: str = "1"
    packages: Dict[str, LockedPackage] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "version": self.version,
            "packages": {
                name: pkg.to_dict() for name, pkg in self.packages.items()
            },
            "metadata": self.metadata,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> LockFile:
        """Create from dictionary."""
        return cls(
            version=data.get("version", "1"),
            packages={
                name: LockedPackage.from_dict(pkg_data)
                for name, pkg_data in data.get("packages", {}).items()
            },
            metadata=data.get("metadata", {}),
        )
    
    def save(self, path: Path) -> None:
        """Save lock file to disk."""
        # Add metadata
        self.metadata["generated_at"] = datetime.utcnow().isoformat() + "Z"
        self.metadata["lockfile_version"] = self.version
        
        # Save to file
        with open(path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)
    
    @classmethod
    def load(cls, path: Path) -> LockFile:
        """Load lock file from disk."""
        if not path.exists():
            return cls()
        
        with open(path, "r") as f:
            data = json.load(f)
        
        return cls.from_dict(data)
    
    def add_package(self, package: Package) -> None:
        """Add package to lock file."""
        locked_pkg = LockedPackage(
            name=package.name,
            version=str(package.version),
            source=package.source,
            path=package.path,
            hash=package.hash,
            signature=package.signature,
            dependencies={
                name: str(dep.version)
                for name, dep in package.dependencies.items()
            },
        )
        
        self.packages[package.name] = locked_pkg
    
    def from_resolution_result(self, result: ResolutionResult) -> None:
        """Create lock file from resolution result."""
        self.packages = {}
        
        for name, package in result.packages.items():
            self.add_package(package)
    
    def validate(self, manifest: Dict[str, Any]) -> bool:
        """Validate lock file against manifest."""
        # Check if all manifest dependencies are locked
        for dep_name, dep_spec in manifest.get("dependencies", {}).items():
            if dep_name not in self.packages:
                return False
            
            # Check if locked version satisfies manifest requirement
            locked_pkg = self.packages[dep_name]
            locked_version = parse_version(locked_pkg.version)
            
            if isinstance(dep_spec, str):
                from .semver import VersionRangeSet
                version_range = VersionRangeSet.parse(dep_spec)
                if not version_range.satisfies(locked_version):
                    return False
        
        return True
    
    def calculate_hash(self) -> str:
        """Calculate SHA256 hash of lock file."""
        sha256 = hashlib.sha256()
        
        # Hash packages (sorted by name)
        packages_dict = {
            name: pkg.to_dict()
            for name, pkg in sorted(self.packages.items())
        }
        
        lock_data = {
            "version": self.version,
            "packages": packages_dict,
        }
        
        sha256.update(json.dumps(lock_data, sort_keys=True).encode())
        return sha256.hexdigest()

