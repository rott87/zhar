#!/usr/bin/env python3
"""
Semver (Semantic Versioning) 2.0.0 implementation for ZPM.

Supports:
- Version parsing (MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD])
- Version comparison
- Version ranges (^, ~, >=, <=, *, =)
- Pre-release versions (alpha, beta, rc)
- Build metadata
"""
from __future__ import annotations

import re
from typing import Optional, List, Tuple, Union
from dataclasses import dataclass, field
from enum import Enum


class VersionComponent(Enum):
    """Version component types."""
    MAJOR = "major"
    MINOR = "minor"
    PATCH = "patch"
    PRERELEASE = "prerelease"
    BUILD = "build"


@dataclass
class Semver:
    """Semantic Version (Semver 2.0.0)."""
    major: int
    minor: int
    patch: int
    prerelease: Optional[str] = None
    build: Optional[str] = None
    
    def __str__(self) -> str:
        """Convert to string."""
        version = f"{self.major}.{self.minor}.{self.patch}"
        if self.prerelease:
            version += f"-{self.prerelease}"
        if self.build:
            version += f"+{self.build}"
        return version
    
    def __repr__(self) -> str:
        """Representation."""
        return f"Semver({self})"
    
    def __eq__(self, other: object) -> bool:
        """Equality comparison."""
        if not isinstance(other, Semver):
            return False
        return (
            self.major == other.major
            and self.minor == other.minor
            and self.patch == other.patch
            and self.prerelease == other.prerelease
        )
    
    def __lt__(self, other: Semver) -> bool:
        """Less than comparison."""
        # Compare major
        if self.major < other.major:
            return True
        if self.major > other.major:
            return False
        
        # Compare minor
        if self.minor < other.minor:
            return True
        if self.minor > other.minor:
            return False
        
        # Compare patch
        if self.patch < other.patch:
            return True
        if self.patch > other.patch:
            return False
        
        # Compare prerelease
        if self.prerelease is None and other.prerelease is None:
            return False
        if self.prerelease is None:
            return False  # Normal version > prerelease
        if other.prerelease is None:
            return True  # Prerelease < normal version
        
        # Compare prerelease identifiers
        self_prerelease = self._parse_prerelease(self.prerelease)
        other_prerelease = self._parse_prerelease(other.prerelease)
        
        return self._compare_prerelease(self_prerelease, other_prerelease) < 0
    
    def __le__(self, other: Semver) -> bool:
        """Less than or equal comparison."""
        return self < other or self == other
    
    def __gt__(self, other: Semver) -> bool:
        """Greater than comparison."""
        return not (self <= other)
    
    def __ge__(self, other: Semver) -> bool:
        """Greater than or equal comparison."""
        return not (self < other)
    
    def _parse_prerelease(self, prerelease: str) -> List[Union[int, str]]:
        """Parse prerelease identifiers."""
        identifiers = []
        for part in prerelease.split("."):
            if part.isdigit():
                identifiers.append(int(part))
            else:
                identifiers.append(part)
        return identifiers
    
    def _compare_prerelease(self, a: List[Union[int, str]], b: List[Union[int, str]]) -> int:
        """Compare prerelease identifiers."""
        max_len = max(len(a), len(b))
        for i in range(max_len):
            a_val = a[i] if i < len(a) else None
            b_val = b[i] if i < len(b) else None
            
            if a_val is None:
                return -1
            if b_val is None:
                return 1
            
            # Numeric identifiers are lower than non-numeric
            if isinstance(a_val, int) and isinstance(b_val, str):
                return -1
            if isinstance(a_val, str) and isinstance(b_val, int):
                return 1
            
            # Compare values
            if a_val < b_val:
                return -1
            if a_val > b_val:
                return 1
        
        return 0
    
    def satisfies(self, range_spec: str) -> bool:
        """Check if version satisfies range specification."""
        return VersionRange.parse(range_spec).satisfies(self)
    
    def bump(self, component: VersionComponent) -> Semver:
        """Bump version component."""
        if component == VersionComponent.MAJOR:
            return Semver(self.major + 1, 0, 0)
        elif component == VersionComponent.MINOR:
            return Semver(self.major, self.minor + 1, 0)
        elif component == VersionComponent.PATCH:
            return Semver(self.major, self.minor, self.patch + 1)
        else:
            raise ValueError(f"Cannot bump {component}")
    
    @classmethod
    def parse(cls, version_str: str) -> Semver:
        """Parse version string."""
        # Remove 'v' prefix if present
        version_str = version_str.lstrip("vV")
        
        # Match semver pattern: MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
        pattern = r"^(\d+)\.(\d+)\.(\d+)(?:-([\w\.-]+))?(?:\+([\w\.-]+))?$"
        match = re.match(pattern, version_str)
        
        if not match:
            raise ValueError(f"Invalid version string: {version_str}")
        
        major = int(match.group(1))
        minor = int(match.group(2))
        patch = int(match.group(3))
        prerelease = match.group(4) if match.group(4) else None
        build = match.group(5) if match.group(5) else None
        
        return cls(major, minor, patch, prerelease, build)
    
    @classmethod
    def from_tuple(cls, version: Tuple[int, int, int, Optional[str], Optional[str]]) -> Semver:
        """Create from tuple."""
        major, minor, patch, prerelease, build = version
        return cls(major, minor, patch, prerelease, build)


class VersionRange:
    """Version range specification."""
    
    def __init__(self, operator: str, version: Optional[Semver] = None):
        """Initialize version range."""
        self.operator = operator
        self.version = version
    
    def satisfies(self, version: Semver) -> bool:
        """Check if version satisfies range."""
        if self.operator == "*" or self.operator == "":
            return True
        
        if self.version is None:
            return False
        
        if self.operator == "=":
            return version == self.version
        elif self.operator == ">=":
            return version >= self.version
        elif self.operator == "<=":
            return version <= self.version
        elif self.operator == ">":
            return version > self.version
        elif self.operator == "<":
            return version < self.version
        elif self.operator == "^":
            return self._satisfies_caret(version)
        elif self.operator == "~":
            return self._satisfies_tilde(version)
        else:
            raise ValueError(f"Unknown operator: {self.operator}")
    
    def _satisfies_caret(self, version: Semver) -> bool:
        """Check if version satisfies caret range (^1.2.3)."""
        if self.version is None:
            return False
        
        # ^1.2.3 allows >=1.2.3 <2.0.0
        if self.version.major > 0:
            return version >= self.version and version < Semver(self.version.major + 1, 0, 0)
        # ^0.2.3 allows >=0.2.3 <0.3.0
        elif self.version.minor > 0:
            return version >= self.version and version < Semver(0, self.version.minor + 1, 0)
        # ^0.0.3 allows >=0.0.3 <0.0.4
        else:
            return version >= self.version and version < Semver(0, 0, self.version.patch + 1)
    
    def _satisfies_tilde(self, version: Semver) -> bool:
        """Check if version satisfies tilde range (~1.2.3)."""
        if self.version is None:
            return False
        
        # ~1.2.3 allows >=1.2.3 <1.3.0
        return version >= self.version and version < Semver(self.version.major, self.version.minor + 1, 0)
    
    @classmethod
    def parse(cls, range_spec: str) -> VersionRange:
        """Parse range specification."""
        range_spec = range_spec.strip()
        
        # Empty or * means any version
        if not range_spec or range_spec == "*":
            return cls("*")
        
        # Parse operator and version
        if range_spec.startswith("^"):
            version_str = range_spec[1:]
            version = Semver.parse(version_str)
            return cls("^", version)
        elif range_spec.startswith("~"):
            version_str = range_spec[1:]
            version = Semver.parse(version_str)
            return cls("~", version)
        elif range_spec.startswith(">="):
            version_str = range_spec[2:]
            version = Semver.parse(version_str)
            return cls(">=", version)
        elif range_spec.startswith("<="):
            version_str = range_spec[2:]
            version = Semver.parse(version_str)
            return cls("<=", version)
        elif range_spec.startswith(">"):
            version_str = range_spec[1:]
            version = Semver.parse(version_str)
            return cls(">", version)
        elif range_spec.startswith("<"):
            version_str = range_spec[1:]
            version = Semver.parse(version_str)
            return cls("<", version)
        elif range_spec.startswith("="):
            version_str = range_spec[1:]
            version = Semver.parse(version_str)
            return cls("=", version)
        else:
            # Default to exact match
            version = Semver.parse(range_spec)
            return cls("=", version)


class VersionRangeSet:
    """Set of version ranges (OR combination)."""
    
    def __init__(self, ranges: List[VersionRange]):
        """Initialize version range set."""
        self.ranges = ranges
    
    def satisfies(self, version: Semver) -> bool:
        """Check if version satisfies any range in set."""
        return any(r.satisfies(version) for r in self.ranges)
    
    @classmethod
    def parse(cls, range_spec: str) -> VersionRangeSet:
        """Parse range specification (supports OR with ||)."""
        ranges = []
        for part in range_spec.split("||"):
            ranges.append(VersionRange.parse(part.strip()))
        return cls(ranges)


def parse_version(version_str: str) -> Semver:
    """Parse version string."""
    return Semver.parse(version_str)


def compare_versions(v1: str, v2: str) -> int:
    """Compare two version strings.
    
    Returns:
        -1 if v1 < v2
        0 if v1 == v2
        1 if v1 > v2
    """
    ver1 = Semver.parse(v1)
    ver2 = Semver.parse(v2)
    
    if ver1 < ver2:
        return -1
    elif ver1 > ver2:
        return 1
    else:
        return 0


def satisfies_range(version: str, range_spec: str) -> bool:
    """Check if version satisfies range specification."""
    ver = Semver.parse(version)
    range_set = VersionRangeSet.parse(range_spec)
    return range_set.satisfies(ver)

