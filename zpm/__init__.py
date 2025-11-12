"""
ZPM (ЖАР Package Manager) v2.

Package manager for ЖАР programming language with:
- Semver versioning
- Dependency resolution
- Package signing (ed25519)
- Vendor cache with verification
- Lock file management
- Central registry support
"""

from .semver import (
    Semver,
    VersionRange,
    VersionRangeSet,
    parse_version,
    compare_versions,
    satisfies_range,
)

from .signing import (
    SigningSystem,
    TrustStore,
    KeyPair,
    Signature,
)

from .resolution import (
    DependencyResolver,
    Dependency,
    Package,
    ResolutionResult,
)

from .lockfile import (
    LockFile,
    LockedPackage,
)

from .vendor import (
    VendorCache,
    VendorMetadata,
)

__version__ = "2.0.0"
__all__ = [
    # Semver
    "Semver",
    "VersionRange",
    "VersionRangeSet",
    "parse_version",
    "compare_versions",
    "satisfies_range",
    # Signing
    "SigningSystem",
    "TrustStore",
    "KeyPair",
    "Signature",
    # Resolution
    "DependencyResolver",
    "Dependency",
    "Package",
    "ResolutionResult",
    # Lockfile
    "LockFile",
    "LockedPackage",
    # Vendor
    "VendorCache",
    "VendorMetadata",
]

