#!/usr/bin/env python3
"""
Version synchronization script
Syncs version between pyproject.toml, rust_core/Cargo.toml, and rust_core/pyproject.toml
"""

import re
import sys
from pathlib import Path
from typing import Tuple, Optional

# Version regex pattern (SemVer)
VERSION_PATTERN = re.compile(r'^(\d+)\.(\d+)\.(\d+)(?:-([\w\.-]+))?(?:\+([\w\.-]+))?$')

def parse_version(version_str: str) -> Tuple[int, int, int, Optional[str], Optional[str]]:
    """Parse SemVer version string"""
    match = VERSION_PATTERN.match(version_str.strip())
    if not match:
        raise ValueError(f"Invalid version format: {version_str}")
    
    major, minor, patch = int(match.group(1)), int(match.group(2)), int(match.group(3))
    prerelease = match.group(4) if match.group(4) else None
    build = match.group(5) if match.group(5) else None
    
    return major, minor, patch, prerelease, build

def format_version(major: int, minor: int, patch: int, prerelease: Optional[str] = None, build: Optional[str] = None) -> str:
    """Format version as SemVer string"""
    version = f"{major}.{minor}.{patch}"
    if prerelease:
        version += f"-{prerelease}"
    if build:
        version += f"+{build}"
    return version

def read_version_from_pyproject(filepath: Path) -> Optional[str]:
    """Read version from pyproject.toml"""
    try:
        content = filepath.read_text(encoding='utf-8')
        # Match version = "x.y.z"
        match = re.search(r'version\s*=\s*["\']([^"\']+)["\']', content)
        if match:
            return match.group(1)
    except Exception as e:
        print(f"Error reading {filepath}: {e}", file=sys.stderr)
    return None

def read_version_from_cargo(filepath: Path) -> Optional[str]:
    """Read version from Cargo.toml"""
    try:
        content = filepath.read_text(encoding='utf-8')
        # Match version = "x.y.z"
        match = re.search(r'^version\s*=\s*["\']([^"\']+)["\']', content, re.MULTILINE)
        if match:
            return match.group(1)
    except Exception as e:
        print(f"Error reading {filepath}: {e}", file=sys.stderr)
    return None

def write_version_to_pyproject(filepath: Path, version: str) -> bool:
    """Write version to pyproject.toml"""
    try:
        content = filepath.read_text(encoding='utf-8')
        # Replace version = "x.y.z"
        new_content = re.sub(
            r'version\s*=\s*["\'][^"\']+["\']',
            f'version = "{version}"',
            content
        )
        filepath.write_text(new_content, encoding='utf-8')
        return True
    except Exception as e:
        print(f"Error writing {filepath}: {e}", file=sys.stderr)
        return False

def write_version_to_cargo(filepath: Path, version: str) -> bool:
    """Write version to Cargo.toml"""
    try:
        content = filepath.read_text(encoding='utf-8')
        # Replace version = "x.y.z"
        new_content = re.sub(
            r'^version\s*=\s*["\'][^"\']+["\']',
            f'version = "{version}"',
            content,
            flags=re.MULTILINE
        )
        filepath.write_text(new_content, encoding='utf-8')
        return True
    except Exception as e:
        print(f"Error writing {filepath}: {e}", file=sys.stderr)
        return False

def main():
    """Main function"""
    project_root = Path(__file__).parent.parent
    
    # File paths
    main_pyproject = project_root / "pyproject.toml"
    rust_cargo = project_root / "rust_core" / "Cargo.toml"
    rust_pyproject = project_root / "rust_core" / "pyproject.toml"
    
    # Check if files exist
    if not main_pyproject.exists():
        print(f"Error: {main_pyproject} not found", file=sys.stderr)
        sys.exit(1)
    
    if not rust_cargo.exists():
        print(f"Error: {rust_cargo} not found", file=sys.stderr)
        sys.exit(1)
    
    if not rust_pyproject.exists():
        print(f"Error: {rust_pyproject} not found", file=sys.stderr)
        sys.exit(1)
    
    # Read current versions
    main_version = read_version_from_pyproject(main_pyproject)
    rust_cargo_version = read_version_from_cargo(rust_cargo)
    rust_pyproject_version = read_version_from_pyproject(rust_pyproject)
    
    print("Current versions:")
    print(f"  pyproject.toml: {main_version}")
    print(f"  rust_core/Cargo.toml: {rust_cargo_version}")
    print(f"  rust_core/pyproject.toml: {rust_pyproject_version}")
    print()
    
    # Determine source version (use main pyproject.toml as source of truth)
    if not main_version:
        print("Error: Could not read version from main pyproject.toml", file=sys.stderr)
        sys.exit(1)
    
    source_version = main_version
    
    # Sync versions
    updated = False
    
    if rust_cargo_version != source_version:
        print(f"Updating rust_core/Cargo.toml: {rust_cargo_version} -> {source_version}")
        if write_version_to_cargo(rust_cargo, source_version):
            updated = True
        else:
            print("Error: Failed to update rust_core/Cargo.toml", file=sys.stderr)
            sys.exit(1)
    
    if rust_pyproject_version != source_version:
        print(f"Updating rust_core/pyproject.toml: {rust_pyproject_version} -> {source_version}")
        if write_version_to_pyproject(rust_pyproject, source_version):
            updated = True
        else:
            print("Error: Failed to update rust_core/pyproject.toml", file=sys.stderr)
            sys.exit(1)
    
    if not updated:
        print("All versions are already synchronized!")
    else:
        print("\n✅ Versions synchronized successfully!")
        print(f"All files now use version: {source_version}")

if __name__ == "__main__":
    main()

