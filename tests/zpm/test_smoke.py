from __future__ import annotations

from pathlib import Path

from zpm.lockfile import LockFile
from zpm.resolution import Package, ResolutionResult
from zpm.semver import parse_version
from zpm.signing import Signature
from zpm.vendor import VendorCache


class _StubSigningSystem:
    """Minimal signing system used for smoke tests (avoids cryptography dependency)."""

    def sign_package(self, package_dir: Path) -> Signature:
        return Signature(
            signature="c2lnbmF0dXJl",  # base64("signature")
            public_key="cHVibGlja2V5",  # base64("publickey")
            algorithm="ed25519",
            timestamp="1970-01-01T00:00:00Z",
        )

    def verify_package(self, package_dir: Path, signature: Signature) -> bool:
        return True


class _StubTrustStore:
    def is_trusted(self, public_key: str) -> bool:
        return True


def test_zpm_lock_and_vendor_smoke(tmp_path):
    """Ensure lockfile generation + vendor cache round-trip works."""

    # Arrange: fake package content
    package_src = tmp_path / "packages" / "demo-lib"
    package_src.mkdir(parents=True)
    (package_src / "main.zhar").write_text('Печат("ok")\n', encoding="utf-8")

    pkg = Package(
        name="demo-lib",
        version=parse_version("1.0.0"),
        source="registry",
        path=str(package_src),
    )

    # Build lock file from a resolution result
    result = ResolutionResult(packages={"demo-lib": pkg})
    lock = LockFile()
    lock.from_resolution_result(result)
    lock_path = tmp_path / "zpm.lock"
    lock.save(lock_path)

    loaded = LockFile.load(lock_path)
    manifest = {"dependencies": {"demo-lib": "*"}}
    assert loaded.validate(manifest)
    assert "demo-lib" in loaded.packages

    # Vendor the package into a cache and verify
    vendor_cache = VendorCache(
        vendor_path=tmp_path / ".zpm" / "vendor",
        signing_system=_StubSigningSystem(),
        trust_store=_StubTrustStore(),
    )

    vendor_cache.vendor_package(pkg, source_path=package_src)
    assert vendor_cache.get_package_path("demo-lib") is not None
    assert vendor_cache.verify_package("demo-lib")

    # Metadata should include hash/signature entries
    assert "demo-lib" in vendor_cache.metadata.packages
    assert "demo-lib" in vendor_cache.metadata.hashes

