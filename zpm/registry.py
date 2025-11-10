#!/usr/bin/env python3
"""
ZPM Registry server.

Provides:
- Package publishing
- Package search
- Package metadata
- Package downloads
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import hashlib
import os
from pathlib import Path
from typing import Dict, Any, Optional

app = Flask(__name__)
CORS(app)

# Registry storage
REGISTRY_DIR = Path("registry")
REGISTRY_DIR.mkdir(exist_ok=True)

PACKAGES_DIR = REGISTRY_DIR / "packages"
PACKAGES_DIR.mkdir(exist_ok=True)

METADATA_FILE = REGISTRY_DIR / "metadata.json"


def load_metadata() -> Dict[str, Any]:
    """Load registry metadata."""
    if METADATA_FILE.exists():
        with open(METADATA_FILE, 'r') as f:
            return json.load(f)
    return {"packages": {}}


def save_metadata(metadata: Dict[str, Any]):
    """Save registry metadata."""
    with open(METADATA_FILE, 'w') as f:
        json.dump(metadata, f, indent=2)


@app.route('/api/packages', methods=['GET'])
def list_packages():
    """List all packages."""
    metadata = load_metadata()
    packages = list(metadata.get("packages", {}).keys())
    return jsonify({'success': True, 'packages': packages})


@app.route('/api/packages/<name>', methods=['GET'])
def get_package(name: str):
    """Get package metadata."""
    metadata = load_metadata()
    packages = metadata.get("packages", {})
    
    if name not in packages:
        return jsonify({'success': False, 'error': 'Package not found'}), 404
    
    return jsonify({'success': True, 'package': packages[name]})


@app.route('/api/packages/<name>/versions', methods=['GET'])
def list_versions(name: str):
    """List package versions."""
    metadata = load_metadata()
    packages = metadata.get("packages", {})
    
    if name not in packages:
        return jsonify({'success': False, 'error': 'Package not found'}), 404
    
    versions = list(packages[name].get("versions", {}).keys())
    return jsonify({'success': True, 'versions': versions})


@app.route('/api/packages/<name>/<version>', methods=['GET'])
def get_version(name: str, version: str):
    """Get specific package version."""
    metadata = load_metadata()
    packages = metadata.get("packages", {})
    
    if name not in packages:
        return jsonify({'success': False, 'error': 'Package not found'}), 404
    
    versions = packages[name].get("versions", {})
    if version not in versions:
        return jsonify({'success': False, 'error': 'Version not found'}), 404
    
    return jsonify({'success': True, 'version': versions[version]})


@app.route('/api/packages/<name>/<version>/download', methods=['GET'])
def download_package(name: str, version: str):
    """Download package."""
    package_dir = PACKAGES_DIR / name / version
    package_file = package_dir / f"{name}-{version}.zhar"
    
    if not package_file.exists():
        return jsonify({'success': False, 'error': 'Package file not found'}), 404
    
    from flask import send_file
    return send_file(str(package_file), as_attachment=True)


@app.route('/api/publish', methods=['POST'])
def publish_package():
    """Publish package to registry."""
    data = request.json
    name = data.get('name')
    version = data.get('version')
    code = data.get('code')
    
    if not name or not version or not code:
        return jsonify({'success': False, 'error': 'Missing required fields'}), 400
    
    # Validate package
    # TODO: Add validation
    
    # Calculate hash
    package_hash = hashlib.sha256(code.encode()).hexdigest()
    
    # Save package
    package_dir = PACKAGES_DIR / name / version
    package_dir.mkdir(parents=True, exist_ok=True)
    
    package_file = package_dir / f"{name}-{version}.zhar"
    with open(package_file, 'w') as f:
        f.write(code)
    
    # Update metadata
    metadata = load_metadata()
    if name not in metadata["packages"]:
        metadata["packages"][name] = {"versions": {}}
    
    metadata["packages"][name]["versions"][version] = {
        "hash": package_hash,
        "file": str(package_file.relative_to(REGISTRY_DIR)),
    }
    
    save_metadata(metadata)
    
    return jsonify({'success': True, 'message': 'Package published'})


@app.route('/api/search', methods=['GET'])
def search_packages():
    """Search packages."""
    query = request.args.get('q', '')
    
    if not query:
        return jsonify({'success': False, 'error': 'No query provided'}), 400
    
    metadata = load_metadata()
    packages = metadata.get("packages", {})
    
    # Simple search (case-insensitive)
    results = [
        name for name in packages.keys()
        if query.lower() in name.lower()
    ]
    
    return jsonify({'success': True, 'results': results})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8081, debug=True)

