"""
ZPM (ЖАР Package Manager) v2.1.

Package manager for ЖАР programming language with:
- Semver versioning with full validation
- Dependency resolution
- Package signing (ed25519)
- Vendor cache with verification
- Lock file management
- Central registry client
- Security policies
- Breaking change detection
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

# New in v2.1
from .registry_client import (
    RegistryClient,
    RegistryConfig,
    RegistryError,
    PackageNotFoundError,
    VersionNotFoundError,
    PackageInfo,
    create_registry_client,
)

from .security_policies import (
    SecurityManager,
    SecurityPolicyConfig,
    SignaturePolicy,
    TrustLevel,
    QuarantineReason,
    create_security_manager,
)

from .semver_validation import (
    SemverValidator,
    BreakingChangeDetector,
    VersionBumpAdvisor,
    RangeResolver,
    validate_version,
    suggest_version_bump,
    check_version_compatibility,
    ChangeType,
    VersionValidationResult,
    VersionBumpSuggestion,
)

__version__ = "2.1.0"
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
    # Registry Client (new)
    "RegistryClient",
    "RegistryConfig",
    "RegistryError",
    "PackageNotFoundError",
    "VersionNotFoundError",
    "PackageInfo",
    "create_registry_client",
    # Security Policies (new)
    "SecurityManager",
    "SecurityPolicyConfig",
    "SignaturePolicy",
    "TrustLevel",
    "QuarantineReason",
    "create_security_manager",
    # Semver Validation (new)
    "SemverValidator",
    "BreakingChangeDetector",
    "VersionBumpAdvisor",
    "RangeResolver",
    "validate_version",
    "suggest_version_bump",
    "check_version_compatibility",
    "ChangeType",
    "VersionValidationResult",
    "VersionBumpSuggestion",
]

