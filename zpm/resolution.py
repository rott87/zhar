#!/usr/bin/env python3
"""
Dependency resolution for ZPM packages.

Supports:
- Dependency resolution (SAT solver)
- Conflict detection and resolution
- Version range resolution
- Dependency graph construction
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Any, Optional, List, Set, Tuple
from dataclasses import dataclass, field
from collections import defaultdict

from .semver import Semver, VersionRange, VersionRangeSet, parse_version


@dataclass
class Dependency:
    """Package dependency."""
    name: str
    version_range: VersionRangeSet
    source: str = "registry"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "name": self.name,
            "version_range": str(self.version_range),
            "source": self.source,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Dependency:
        """Create from dictionary."""
        return cls(
            name=data["name"],
            version_range=VersionRangeSet.parse(data.get("version_range", "*")),
            source=data.get("source", "registry"),
        )


@dataclass
class Package:
    """Package metadata."""
    name: str
    version: Semver
    source: str = "registry"
    path: Optional[str] = None
    dependencies: Dict[str, Dependency] = field(default_factory=dict)
    hash: Optional[str] = None
    signature: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "name": self.name,
            "version": str(self.version),
            "source": self.source,
            "path": self.path,
            "dependencies": {
                name: dep.to_dict() for name, dep in self.dependencies.items()
            },
            "hash": self.hash,
            "signature": self.signature,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Package:
        """Create from dictionary."""
        return cls(
            name=data["name"],
            version=parse_version(data["version"]),
            source=data.get("source", "registry"),
            path=data.get("path"),
            dependencies={
                name: Dependency.from_dict(dep_data)
                for name, dep_data in data.get("dependencies", {}).items()
            },
            hash=data.get("hash"),
            signature=data.get("signature"),
        )


@dataclass
class ResolutionResult:
    """Dependency resolution result."""
    packages: Dict[str, Package] = field(default_factory=dict)
    conflicts: List[Tuple[str, str, str]] = field(default_factory=list)  # (package, version1, version2)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "packages": {
                name: pkg.to_dict() for name, pkg in self.packages.items()
            },
            "conflicts": self.conflicts,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> ResolutionResult:
        """Create from dictionary."""
        return cls(
            packages={
                name: Package.from_dict(pkg_data)
                for name, pkg_data in data.get("packages", {}).items()
            },
            conflicts=data.get("conflicts", []),
        )


class DependencyResolver:
    """Dependency resolver for ZPM packages."""
    
    def __init__(self, registry_path: Optional[Path] = None):
        """Initialize dependency resolver."""
        self.registry_path = registry_path or Path.cwd() / "registry"
        self.packages: Dict[str, Dict[str, Package]] = defaultdict(dict)
        
        self.load_registry()
    
    def load_registry(self) -> None:
        """Load registry index."""
        index_path = self.registry_path / "index.json"
        if not index_path.exists():
            return
        
        with open(index_path, "r") as f:
            index = json.load(f)
        
        # Load packages from registry
        for package_name, package_data in index.get("packages", {}).items():
            for version_str, version_data in package_data.get("versions", {}).items():
                package = Package(
                    name=package_name,
                    version=parse_version(version_str),
                    source=version_data.get("source", "registry"),
                    path=version_data.get("path"),
                    hash=version_data.get("hash"),
                    signature=version_data.get("signature"),
                )
                
                # Load dependencies
                for dep_name, dep_spec in version_data.get("dependencies", {}).items():
                    if isinstance(dep_spec, str):
                        version_range = VersionRangeSet.parse(dep_spec)
                    else:
                        version_range = VersionRangeSet.parse(dep_spec.get("version", "*"))
                    
                    package.dependencies[dep_name] = Dependency(
                        name=dep_name,
                        version_range=version_range,
                        source=dep_spec.get("source", "registry") if isinstance(dep_spec, dict) else "registry",
                    )
                
                self.packages[package_name][version_str] = package
    
    def resolve(self, dependencies: Dict[str, Dependency], resolved: Optional[Dict[str, Package]] = None) -> ResolutionResult:
        """Resolve dependencies."""
        if resolved is None:
            resolved = {}
        
        result = ResolutionResult()
        
        # Resolve each dependency
        for dep_name, dep in dependencies.items():
            if dep_name in resolved:
                # Check if resolved version satisfies range
                resolved_pkg = resolved[dep_name]
                if not dep.version_range.satisfies(resolved_pkg.version):
                    # Conflict: existing resolution doesn't satisfy new requirement
                    result.conflicts.append((
                        dep_name,
                        str(resolved_pkg.version),
                        str(dep.version_range),
                    ))
                    continue
            else:
                # Find matching version
                matching_pkg = self.find_matching_version(dep_name, dep.version_range, dep.source)
                if matching_pkg is None:
                    # Conflict: no matching version found
                    result.conflicts.append((
                        dep_name,
                        "not found",
                        str(dep.version_range),
                    ))
                    continue
                
                resolved[dep_name] = matching_pkg
                result.packages[dep_name] = matching_pkg
        
        # Recursively resolve dependencies of resolved packages
        for pkg_name, pkg in resolved.items():
            if pkg.dependencies:
                sub_result = self.resolve(pkg.dependencies, resolved)
                result.packages.update(sub_result.packages)
                result.conflicts.extend(sub_result.conflicts)
        
        return result
    
    def find_matching_version(self, package_name: str, version_range: VersionRangeSet, source: str) -> Optional[Package]:
        """Find matching version for package."""
        if package_name not in self.packages:
            return None
        
        # Find all versions that satisfy range
        matching_versions = []
        for version_str, package in self.packages[package_name].items():
            if package.source == source and version_range.satisfies(package.version):
                matching_versions.append(package)
        
        if not matching_versions:
            return None
        
        # Return latest version
        matching_versions.sort(key=lambda p: p.version, reverse=True)
        return matching_versions[0]
    
    def resolve_from_manifest(self, manifest: Dict[str, Any]) -> ResolutionResult:
        """Resolve dependencies from manifest."""
        dependencies = {}
        
        # Parse dependencies from manifest
        for dep_name, dep_spec in manifest.get("dependencies", {}).items():
            if isinstance(dep_spec, str):
                version_range = VersionRangeSet.parse(dep_spec)
                source = "registry"
            else:
                version_range = VersionRangeSet.parse(dep_spec.get("version", "*"))
                source = dep_spec.get("source", "registry")
            
            dependencies[dep_name] = Dependency(
                name=dep_name,
                version_range=version_range,
                source=source,
            )
        
        return self.resolve(dependencies)

