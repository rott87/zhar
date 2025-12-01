#!/usr/bin/env python3
"""
═══════════════════════════════════════════════════════════════════════════════
ЖАР Runner Dashboard v2.0 - Enhanced Web Server
═══════════════════════════════════════════════════════════════════════════════
📅 Build: 01.12.2025
🔥 Графичен панел за управление на тестовите runners
═══════════════════════════════════════════════════════════════════════════════
"""

import json
import os
import subprocess
import threading
import time
import psutil
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from collections import deque

from flask import Flask, jsonify, render_template_string, request, Response
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ═══════════════════════════════════════════════════════════════════════════════
# Configuration
# ═══════════════════════════════════════════════════════════════════════════════

PROJECT_ROOT = Path(__file__).parent.parent.parent
RUNNERS_DIR = PROJECT_ROOT / "runners"
RESULTS_DIR = PROJECT_ROOT / "test-results"

# Runner definitions
RUNNERS = {
    "python": {
        "name": "Python Tests",
        "icon": "🐍",
        "color": "#3776ab",
        "service": "zhar-runner-python",
        "description": "pytest, coverage, ruff, black, mypy",
        "estimated_time": "2-5 мин"
    },
    "rust": {
        "name": "Rust Tests", 
        "icon": "🦀",
        "color": "#dea584",
        "service": "zhar-runner-rust",
        "description": "cargo test, clippy, rustfmt, tarpaulin",
        "estimated_time": "3-8 мин"
    },
    "integration": {
        "name": "Integration Tests",
        "icon": "🔗",
        "color": "#28a745",
        "service": "zhar-runner-integration",
        "description": "Golden tests, parser, VM, compiler",
        "estimated_time": "5-10 мин"
    },
    "benchmark": {
        "name": "Benchmarks",
        "icon": "📊",
        "color": "#6f42c1",
        "service": "zhar-runner-benchmark",
        "description": "Performance benchmarks",
        "estimated_time": "10-15 мин"
    },
    "ci": {
        "name": "CI Runner",
        "icon": "🏃",
        "color": "#fd7e14",
        "service": "zhar-runner-ci",
        "description": "Full CI pipeline (Python + Rust + Node)",
        "estimated_time": "15-25 мин"
    }
}

# Store for runner status, logs, and history
runner_status: dict[str, dict[str, Any]] = {}
runner_logs: dict[str, deque] = {k: deque(maxlen=500) for k in RUNNERS}
test_history: list[dict] = []
system_stats: deque = deque(maxlen=60)  # Last 60 readings

# Queue for sequential execution
test_queue: deque = deque()
queue_running = False
queue_lock = threading.Lock()

# Settings
settings = {
    "sequential_mode": True,  # Run tests one by one
    "max_parallel": 1,        # Max parallel runners
    "auto_cleanup": True,     # Auto cleanup after tests
    "resource_limits": {
        "python": {"cpu": "1.0", "memory": "512M"},
        "rust": {"cpu": "1.5", "memory": "1G"},
        "integration": {"cpu": "1.0", "memory": "512M"},
        "benchmark": {"cpu": "2.0", "memory": "1G"},
        "ci": {"cpu": "2.0", "memory": "2G"}
    }
}

# ═══════════════════════════════════════════════════════════════════════════════
# Helper Functions
# ═══════════════════════════════════════════════════════════════════════════════

def get_system_stats():
    """Get current system statistics."""
    try:
        cpu = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        # Get Docker stats if available
        docker_containers = 0
        try:
            result = subprocess.run(
                ["docker", "ps", "-q"],
                capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0:
                docker_containers = len(result.stdout.strip().split('\n')) if result.stdout.strip() else 0
        except:
            pass
        
        return {
            "timestamp": datetime.now().isoformat(),
            "cpu_percent": cpu,
            "memory_percent": memory.percent,
            "memory_used_gb": round(memory.used / (1024**3), 2),
            "memory_total_gb": round(memory.total / (1024**3), 2),
            "disk_percent": disk.percent,
            "disk_used_gb": round(disk.used / (1024**3), 2),
            "disk_total_gb": round(disk.total / (1024**3), 2),
            "docker_containers": docker_containers
        }
    except Exception as e:
        return {"error": str(e)}


def collect_system_stats():
    """Background thread to collect system stats."""
    while True:
        stats = get_system_stats()
        system_stats.append(stats)
        time.sleep(5)


# Start stats collection thread
stats_thread = threading.Thread(target=collect_system_stats, daemon=True)
stats_thread.start()


def get_docker_status():
    """Get status of all docker containers."""
    try:
        result = subprocess.run(
            ["docker", "compose", "-f", str(RUNNERS_DIR / "docker-compose.yml"), "ps", "--format", "json"],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0 and result.stdout.strip():
            containers = []
            for line in result.stdout.strip().split('\n'):
                if line:
                    try:
                        containers.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass
            return containers
    except Exception as e:
        print(f"Error getting docker status: {e}")
    return []


def get_runner_status(runner_id: str) -> dict:
    """Get status of a specific runner."""
    containers = get_docker_status()
    runner_info = RUNNERS.get(runner_id, {})
    service_name = runner_info.get("service", "")
    
    status_info = runner_status.get(runner_id, {})
    
    for container in containers:
        if service_name in container.get("Name", "") or service_name in container.get("Service", ""):
            return {
                "id": runner_id,
                "status": container.get("State", "unknown"),
                "health": container.get("Health", "unknown"),
                "running": container.get("State") == "running",
                "started": status_info.get("started"),
                "exit_code": status_info.get("exit_code"),
                **runner_info
            }
    
    return {
        "id": runner_id,
        "status": status_info.get("status", "stopped"),
        "health": "unknown",
        "running": False,
        "started": status_info.get("started"),
        "exit_code": status_info.get("exit_code"),
        **runner_info
    }


def run_runner(runner_id: str) -> dict:
    """Start a runner - uses queue in sequential mode."""
    runner_info = RUNNERS.get(runner_id)
    if not runner_info:
        return {"success": False, "error": "Unknown runner"}
    
    # Check if sequential mode is enabled
    if settings["sequential_mode"]:
        # Check if another runner is running
        running_count = sum(1 for rid in RUNNERS if get_runner_status(rid).get("running", False))
        
        if running_count >= settings["max_parallel"]:
            # Add to queue instead
            return add_to_queue(runner_id)
    
    return run_runner_internal(runner_id)


def stop_runner(runner_id: str) -> dict:
    """Stop a runner."""
    runner_info = RUNNERS.get(runner_id)
    if not runner_info:
        return {"success": False, "error": "Unknown runner"}
    
    try:
        subprocess.run(
            ["docker", "compose", "-f", str(RUNNERS_DIR / "docker-compose.yml"),
             "stop", runner_info["service"]],
            capture_output=True, timeout=30,
            cwd=str(PROJECT_ROOT)
        )
        
        if runner_id in runner_status:
            runner_status[runner_id]["status"] = "stopped"
        
        return {"success": True, "message": f"Stopped {runner_info['name']}"}
    
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_test_results(runner_id: str) -> dict:
    """Get test results for a runner."""
    results_path = RESULTS_DIR / runner_id
    results = {"files": [], "summary": {}}
    
    if results_path.exists():
        for file in results_path.iterdir():
            if file.is_file():
                stat = file.stat()
                content = ""
                try:
                    if file.suffix in ['.log', '.txt', '.xml', '.json']:
                        content = file.read_text()[-10000:]  # Last 10000 chars
                except:
                    pass
                
                results["files"].append({
                    "name": file.name,
                    "size": stat.st_size,
                    "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    "content": content
                })
    
    return results


def process_queue():
    """Process test queue - run tests one by one."""
    global queue_running
    
    while True:
        with queue_lock:
            if not test_queue:
                queue_running = False
                return
            
            # Check if any runner is currently running
            running_count = sum(1 for rid in RUNNERS if get_runner_status(rid).get("running", False))
            
            if running_count >= settings["max_parallel"]:
                time.sleep(2)
                continue
            
            runner_id = test_queue.popleft()
        
        # Run the test
        run_runner_internal(runner_id)
        
        # Wait for completion if sequential mode
        if settings["sequential_mode"]:
            while get_runner_status(runner_id).get("running", False):
                time.sleep(2)
            time.sleep(1)  # Small delay between tests


def run_runner_internal(runner_id: str) -> dict:
    """Internal runner execution."""
    runner_info = RUNNERS.get(runner_id)
    if not runner_info:
        return {"success": False, "error": "Unknown runner"}
    
    try:
        # Clear previous logs
        runner_logs[runner_id] = deque(maxlen=500)
        
        result = subprocess.Popen(
            ["docker", "compose", "-f", str(RUNNERS_DIR / "docker-compose.yml"), 
             "up", runner_info["service"], "--build"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            cwd=str(PROJECT_ROOT)
        )
        
        start_time = datetime.now()
        runner_status[runner_id] = {
            "process": result,
            "started": start_time.isoformat(),
            "status": "running"
        }
        
        # Start log reader thread
        def read_logs():
            for line in result.stdout:
                line = line.strip()
                if line:
                    runner_logs[runner_id].append({
                        "time": datetime.now().isoformat(),
                        "text": line
                    })
            
            exit_code = result.wait()
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            runner_status[runner_id]["status"] = "completed" if exit_code == 0 else "failed"
            runner_status[runner_id]["exit_code"] = exit_code
            runner_status[runner_id]["duration"] = duration
            
            # Add to history
            test_history.append({
                "runner_id": runner_id,
                "runner_name": runner_info["name"],
                "started": start_time.isoformat(),
                "ended": end_time.isoformat(),
                "duration": duration,
                "exit_code": exit_code,
                "status": "success" if exit_code == 0 else "failed"
            })
            
            # Keep only last 50 history entries
            while len(test_history) > 50:
                test_history.pop(0)
        
        thread = threading.Thread(target=read_logs, daemon=True)
        thread.start()
        
        return {"success": True, "message": f"Started {runner_info['name']}"}
    
    except Exception as e:
        return {"success": False, "error": str(e)}


def add_to_queue(runner_id: str) -> dict:
    """Add runner to queue."""
    global queue_running
    
    if runner_id not in RUNNERS:
        return {"success": False, "error": "Unknown runner"}
    
    with queue_lock:
        if runner_id in test_queue:
            return {"success": False, "error": f"{runner_id} already in queue"}
        
        test_queue.append(runner_id)
        
        # Start queue processor if not running
        if not queue_running:
            queue_running = True
            thread = threading.Thread(target=process_queue, daemon=True)
            thread.start()
    
    position = list(test_queue).index(runner_id) + 1 if runner_id in test_queue else 0
    return {"success": True, "message": f"Added {runner_id} to queue (position {position})", "position": position}


def run_all_tests() -> dict:
    """Run all test runners sequentially via queue."""
    global queue_running
    
    try:
        runners_to_add = ["python", "rust", "integration"]
        
        with queue_lock:
            for runner_id in runners_to_add:
                if runner_id not in test_queue:
                    test_queue.append(runner_id)
            
            # Start queue processor if not running
            if not queue_running:
                queue_running = True
                thread = threading.Thread(target=process_queue, daemon=True)
                thread.start()
        
        return {
            "success": True, 
            "message": f"Added {len(runners_to_add)} runners to queue (sequential mode)",
            "queue": list(test_queue)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# ═══════════════════════════════════════════════════════════════════════════════
# Enhanced HTML Template
# ═══════════════════════════════════════════════════════════════════════════════

DASHBOARD_HTML = '''
<!DOCTYPE html>
<html lang="bg">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🔥 ЖАР Runner Dashboard v2.0</title>
    <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        :root {
            --bg-primary: #0a0a0f;
            --bg-secondary: #12121a;
            --bg-tertiary: #1a1a25;
            --bg-card: #15151f;
            --border-color: #2a2a3a;
            --border-glow: rgba(255, 107, 53, 0.3);
            --text-primary: #f0f0f5;
            --text-secondary: #8888a0;
            --text-muted: #555570;
            --accent-fire: #ff6b35;
            --accent-orange: #f7931e;
            --accent-yellow: #ffcc00;
            --accent-green: #00d26a;
            --accent-red: #ff4757;
            --accent-blue: #3b82f6;
            --accent-purple: #a855f7;
            --accent-cyan: #06b6d4;
            --gradient-fire: linear-gradient(135deg, #ff6b35 0%, #f7931e 50%, #ffcc00 100%);
            --shadow-glow: 0 0 40px rgba(255, 107, 53, 0.15);
        }
        
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background: var(--bg-primary);
            color: var(--text-primary);
            min-height: 100vh;
            overflow-x: hidden;
        }
        
        /* Animated background */
        body::before {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: 
                radial-gradient(circle at 20% 80%, rgba(255, 107, 53, 0.08) 0%, transparent 50%),
                radial-gradient(circle at 80% 20%, rgba(247, 147, 30, 0.06) 0%, transparent 50%),
                radial-gradient(circle at 50% 50%, rgba(255, 204, 0, 0.04) 0%, transparent 70%);
            pointer-events: none;
            z-index: -1;
        }
        
        .header {
            background: var(--gradient-fire);
            padding: 1rem 2rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: var(--shadow-glow);
            position: sticky;
            top: 0;
            z-index: 100;
        }
        
        .header h1 {
            font-size: 1.5rem;
            font-weight: 800;
            display: flex;
            align-items: center;
            gap: 0.5rem;
            color: #000;
            text-shadow: 0 1px 2px rgba(255,255,255,0.2);
        }
        
        .header h1 .version {
            font-size: 0.7rem;
            font-weight: 600;
            background: rgba(0,0,0,0.2);
            padding: 0.2rem 0.5rem;
            border-radius: 4px;
        }
        
        .header-controls {
            display: flex;
            align-items: center;
            gap: 1rem;
        }
        
        .header-btn {
            background: rgba(0,0,0,0.2);
            border: none;
            padding: 0.5rem 1rem;
            border-radius: 8px;
            color: #000;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s;
            display: flex;
            align-items: center;
            gap: 0.4rem;
        }
        
        .header-btn:hover {
            background: rgba(0,0,0,0.3);
            transform: scale(1.05);
        }
        
        .header-info {
            display: flex;
            align-items: center;
            gap: 1rem;
            color: #000;
            font-weight: 500;
            font-size: 0.9rem;
        }
        
        .time-display {
            font-family: 'JetBrains Mono', monospace;
            background: rgba(0,0,0,0.2);
            padding: 0.3rem 0.8rem;
            border-radius: 6px;
        }
        
        .container {
            max-width: 1800px;
            margin: 0 auto;
            padding: 1.5rem;
        }
        
        /* Stats Grid */
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(6, 1fr);
            gap: 1rem;
            margin-bottom: 1.5rem;
        }
        
        @media (max-width: 1400px) {
            .stats-grid { grid-template-columns: repeat(3, 1fr); }
        }
        
        @media (max-width: 800px) {
            .stats-grid { grid-template-columns: repeat(2, 1fr); }
        }
        
        .stat-card {
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            padding: 1rem;
            position: relative;
            overflow: hidden;
            transition: all 0.3s;
        }
        
        .stat-card:hover {
            border-color: var(--accent-fire);
            box-shadow: 0 0 20px rgba(255, 107, 53, 0.1);
            transform: translateY(-2px);
        }
        
        .stat-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: var(--gradient-fire);
            opacity: 0;
            transition: opacity 0.3s;
        }
        
        .stat-card:hover::before {
            opacity: 1;
        }
        
        .stat-icon {
            font-size: 1.5rem;
            margin-bottom: 0.5rem;
        }
        
        .stat-value {
            font-size: 1.8rem;
            font-weight: 700;
            font-family: 'JetBrains Mono', monospace;
            line-height: 1;
        }
        
        .stat-label {
            color: var(--text-secondary);
            font-size: 0.75rem;
            margin-top: 0.3rem;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .stat-trend {
            font-size: 0.7rem;
            margin-top: 0.3rem;
            display: flex;
            align-items: center;
            gap: 0.2rem;
        }
        
        .stat-trend.up { color: var(--accent-green); }
        .stat-trend.down { color: var(--accent-red); }
        
        /* Main Layout */
        .main-grid {
            display: grid;
            grid-template-columns: 1fr 400px;
            gap: 1.5rem;
        }
        
        @media (max-width: 1200px) {
            .main-grid { grid-template-columns: 1fr; }
        }
        
        /* Runners Section */
        .section {
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            overflow: hidden;
        }
        
        .section-header {
            padding: 1rem 1.5rem;
            border-bottom: 1px solid var(--border-color);
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: var(--bg-tertiary);
        }
        
        .section-title {
            font-size: 1rem;
            font-weight: 700;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        
        .section-body {
            padding: 1rem;
        }
        
        /* Runner Cards */
        .runners-list {
            display: flex;
            flex-direction: column;
            gap: 0.8rem;
        }
        
        .runner-card {
            background: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            overflow: hidden;
            transition: all 0.3s;
        }
        
        .runner-card:hover {
            border-color: var(--accent-fire);
            box-shadow: 0 4px 20px rgba(0,0,0,0.3);
        }
        
        .runner-card.running {
            border-color: var(--accent-green);
            box-shadow: 0 0 20px rgba(0, 210, 106, 0.1);
        }
        
        .runner-card.failed {
            border-color: var(--accent-red);
        }
        
        .runner-main {
            padding: 1rem;
            display: flex;
            align-items: center;
            gap: 1rem;
        }
        
        .runner-icon {
            font-size: 2rem;
            width: 50px;
            height: 50px;
            display: flex;
            align-items: center;
            justify-content: center;
            background: var(--bg-tertiary);
            border-radius: 10px;
            flex-shrink: 0;
        }
        
        .runner-info {
            flex: 1;
            min-width: 0;
        }
        
        .runner-name {
            font-weight: 600;
            font-size: 0.95rem;
            margin-bottom: 0.2rem;
        }
        
        .runner-desc {
            font-size: 0.75rem;
            color: var(--text-secondary);
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }
        
        .runner-meta {
            font-size: 0.7rem;
            color: var(--text-muted);
            margin-top: 0.3rem;
        }
        
        .runner-status {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            flex-shrink: 0;
        }
        
        .status-badge {
            padding: 0.3rem 0.6rem;
            border-radius: 6px;
            font-size: 0.7rem;
            font-weight: 600;
            text-transform: uppercase;
        }
        
        .status-badge.running {
            background: rgba(0, 210, 106, 0.15);
            color: var(--accent-green);
        }
        
        .status-badge.stopped {
            background: rgba(136, 136, 160, 0.15);
            color: var(--text-secondary);
        }
        
        .status-badge.failed {
            background: rgba(255, 71, 87, 0.15);
            color: var(--accent-red);
        }
        
        .status-badge.completed {
            background: rgba(59, 130, 246, 0.15);
            color: var(--accent-blue);
        }
        
        .runner-actions {
            display: flex;
            gap: 0.5rem;
            padding: 0 1rem 1rem;
        }
        
        .btn {
            flex: 1;
            padding: 0.6rem;
            border: none;
            border-radius: 8px;
            font-size: 0.8rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 0.3rem;
        }
        
        .btn-start {
            background: var(--accent-green);
            color: #000;
        }
        
        .btn-start:hover:not(:disabled) {
            background: #00e676;
            transform: scale(1.02);
        }
        
        .btn-stop {
            background: var(--accent-red);
            color: #fff;
        }
        
        .btn-stop:hover:not(:disabled) {
            background: #ff6b81;
            transform: scale(1.02);
        }
        
        .btn-logs {
            background: var(--bg-tertiary);
            color: var(--text-primary);
            border: 1px solid var(--border-color);
        }
        
        .btn-logs:hover {
            background: var(--border-color);
        }
        
        .btn:disabled {
            opacity: 0.4;
            cursor: not-allowed;
        }
        
        /* Logs Panel */
        .logs-panel {
            background: var(--bg-primary);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            margin: 0 1rem 1rem;
            max-height: 150px;
            overflow-y: auto;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.7rem;
            display: none;
        }
        
        .logs-panel.active {
            display: block;
        }
        
        .log-line {
            padding: 0.3rem 0.8rem;
            border-bottom: 1px solid var(--border-color);
        }
        
        .log-line:last-child {
            border-bottom: none;
        }
        
        .log-time {
            color: var(--text-muted);
            margin-right: 0.5rem;
        }
        
        .log-text {
            color: var(--text-secondary);
        }
        
        .log-text.error {
            color: var(--accent-red);
        }
        
        .log-text.success {
            color: var(--accent-green);
        }
        
        /* Right Panel */
        .right-panel {
            display: flex;
            flex-direction: column;
            gap: 1.5rem;
        }
        
        /* System Monitor */
        .system-chart {
            height: 150px;
            padding: 0.5rem;
        }
        
        .system-stats {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 0.8rem;
            padding: 1rem;
        }
        
        .sys-stat {
            background: var(--bg-secondary);
            padding: 0.8rem;
            border-radius: 8px;
        }
        
        .sys-stat-label {
            font-size: 0.7rem;
            color: var(--text-muted);
            text-transform: uppercase;
            margin-bottom: 0.3rem;
        }
        
        .sys-stat-value {
            font-size: 1.2rem;
            font-weight: 700;
            font-family: 'JetBrains Mono', monospace;
        }
        
        .sys-stat-bar {
            height: 4px;
            background: var(--bg-tertiary);
            border-radius: 2px;
            margin-top: 0.4rem;
            overflow: hidden;
        }
        
        .sys-stat-fill {
            height: 100%;
            border-radius: 2px;
            transition: width 0.5s;
        }
        
        /* History */
        .history-list {
            max-height: 300px;
            overflow-y: auto;
        }
        
        .history-item {
            display: flex;
            align-items: center;
            gap: 0.8rem;
            padding: 0.8rem 1rem;
            border-bottom: 1px solid var(--border-color);
        }
        
        .history-item:last-child {
            border-bottom: none;
        }
        
        .history-icon {
            font-size: 1.2rem;
        }
        
        .history-info {
            flex: 1;
        }
        
        .history-name {
            font-weight: 600;
            font-size: 0.85rem;
        }
        
        .history-time {
            font-size: 0.7rem;
            color: var(--text-muted);
        }
        
        .history-status {
            font-size: 0.7rem;
            font-weight: 600;
        }
        
        .history-status.success {
            color: var(--accent-green);
        }
        
        .history-status.failed {
            color: var(--accent-red);
        }
        
        .history-duration {
            font-size: 0.7rem;
            color: var(--text-secondary);
            font-family: 'JetBrains Mono', monospace;
        }
        
        /* Toast */
        .toast-container {
            position: fixed;
            bottom: 1.5rem;
            right: 1.5rem;
            z-index: 1000;
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
        }
        
        .toast {
            background: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            padding: 1rem 1.5rem;
            box-shadow: 0 10px 40px rgba(0,0,0,0.5);
            display: flex;
            align-items: center;
            gap: 0.8rem;
            transform: translateX(120%);
            transition: transform 0.3s;
            min-width: 300px;
        }
        
        .toast.show {
            transform: translateX(0);
        }
        
        .toast.success { border-left: 4px solid var(--accent-green); }
        .toast.error { border-left: 4px solid var(--accent-red); }
        .toast.info { border-left: 4px solid var(--accent-blue); }
        
        .toast-icon { font-size: 1.5rem; }
        .toast-message { font-size: 0.9rem; }
        
        /* Scrollbar */
        ::-webkit-scrollbar {
            width: 6px;
            height: 6px;
        }
        
        ::-webkit-scrollbar-track {
            background: var(--bg-tertiary);
        }
        
        ::-webkit-scrollbar-thumb {
            background: var(--border-color);
            border-radius: 3px;
        }
        
        ::-webkit-scrollbar-thumb:hover {
            background: var(--text-muted);
        }
        
        /* Animations */
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
        
        .loading {
            display: inline-block;
            width: 16px;
            height: 16px;
            border: 2px solid var(--border-color);
            border-top-color: var(--accent-fire);
            border-radius: 50%;
            animation: spin 1s linear infinite;
        }
        
        .pulse {
            animation: pulse 2s ease-in-out infinite;
        }
        
        /* Footer */
        .footer {
            text-align: center;
            padding: 2rem;
            color: var(--text-muted);
            font-size: 0.8rem;
        }
        
        .footer a {
            color: var(--accent-fire);
            text-decoration: none;
        }
        
        /* Modal */
        .modal-overlay {
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: rgba(0, 0, 0, 0.8);
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 1000;
            opacity: 0;
            visibility: hidden;
            transition: all 0.3s;
        }
        
        .modal-overlay.show {
            opacity: 1;
            visibility: visible;
        }
        
        .modal {
            background: var(--bg-secondary);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            width: 90%;
            max-width: 500px;
            transform: translateY(-20px);
            transition: transform 0.3s;
        }
        
        .modal-overlay.show .modal {
            transform: translateY(0);
        }
        
        .modal-header {
            padding: 1.2rem 1.5rem;
            border-bottom: 1px solid var(--border-color);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        .modal-header h3 {
            font-size: 1.1rem;
            font-weight: 700;
        }
        
        .modal-close {
            background: none;
            border: none;
            color: var(--text-secondary);
            font-size: 1.2rem;
            cursor: pointer;
            padding: 0.3rem;
            border-radius: 4px;
            transition: all 0.2s;
        }
        
        .modal-close:hover {
            background: var(--bg-tertiary);
            color: var(--text-primary);
        }
        
        .modal-body {
            padding: 1.5rem;
        }
        
        .setting-group {
            margin-bottom: 1.5rem;
        }
        
        .setting-group:last-child {
            margin-bottom: 0;
        }
        
        .setting-label {
            display: flex;
            align-items: center;
            gap: 0.8rem;
            font-weight: 600;
            cursor: pointer;
        }
        
        .setting-label input[type="checkbox"] {
            width: 18px;
            height: 18px;
            accent-color: var(--accent-fire);
        }
        
        .setting-label input[type="range"] {
            flex: 1;
            accent-color: var(--accent-fire);
        }
        
        .setting-desc {
            font-size: 0.8rem;
            color: var(--text-muted);
            margin-top: 0.3rem;
            margin-left: 2rem;
        }
        
        .resource-table {
            background: var(--bg-tertiary);
            border-radius: 8px;
            padding: 0.8rem;
            margin-top: 0.8rem;
        }
        
        .resource-row {
            display: flex;
            justify-content: space-between;
            padding: 0.5rem 0;
            border-bottom: 1px solid var(--border-color);
            font-size: 0.85rem;
        }
        
        .resource-row:last-child {
            border-bottom: none;
        }
        
        .resource-row span:last-child {
            color: var(--text-secondary);
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.75rem;
        }
        
        /* Queue Indicator */
        .queue-indicator {
            position: fixed;
            bottom: 1.5rem;
            left: 1.5rem;
            background: var(--bg-secondary);
            border: 1px solid var(--accent-fire);
            border-radius: 12px;
            padding: 0.8rem 1rem;
            display: flex;
            align-items: center;
            gap: 0.8rem;
            box-shadow: 0 4px 20px rgba(255, 107, 53, 0.2);
            z-index: 100;
            animation: slideIn 0.3s ease;
        }
        
        @keyframes slideIn {
            from {
                transform: translateX(-100%);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }
        
        .queue-icon {
            font-size: 1.5rem;
        }
        
        .queue-info {
            display: flex;
            flex-direction: column;
        }
        
        .queue-title {
            font-size: 0.7rem;
            color: var(--text-muted);
            text-transform: uppercase;
        }
        
        .queue-count {
            font-size: 1.2rem;
            font-weight: 700;
            font-family: 'JetBrains Mono', monospace;
            color: var(--accent-fire);
        }
        
        .queue-clear {
            background: var(--bg-tertiary);
            border: none;
            color: var(--text-secondary);
            width: 24px;
            height: 24px;
            border-radius: 4px;
            cursor: pointer;
            transition: all 0.2s;
        }
        
        .queue-clear:hover {
            background: var(--accent-red);
            color: #fff;
        }
        
        /* Sequential mode badge */
        .mode-badge {
            background: rgba(255, 107, 53, 0.15);
            color: var(--accent-fire);
            padding: 0.2rem 0.6rem;
            border-radius: 4px;
            font-size: 0.7rem;
            font-weight: 600;
            margin-left: auto;
        }
    </style>
</head>
<body>
    <header class="header">
        <h1>
            🔥 ЖАР Runner Dashboard
            <span class="version">v2.0</span>
        </h1>
        <div class="header-controls">
            <button class="header-btn" onclick="toggleSettings()">
                ⚙️ Settings
            </button>
            <button class="header-btn" onclick="runAllTests()">
                🚀 Run All
            </button>
            <button class="header-btn" onclick="refreshAll()">
                🔄 Refresh
            </button>
        </div>
        <div class="header-info">
            <span class="time-display" id="current-time"></span>
        </div>
    </header>
    
    <div class="container">
        <!-- Stats Grid -->
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-icon">🏃</div>
                <div class="stat-value" id="stat-runners">5</div>
                <div class="stat-label">Runners</div>
            </div>
            <div class="stat-card">
                <div class="stat-icon">✅</div>
                <div class="stat-value" style="color: var(--accent-green)" id="stat-running">0</div>
                <div class="stat-label">Running</div>
            </div>
            <div class="stat-card">
                <div class="stat-icon">💾</div>
                <div class="stat-value" id="stat-memory">-</div>
                <div class="stat-label">Memory</div>
            </div>
            <div class="stat-card">
                <div class="stat-icon">⚡</div>
                <div class="stat-value" id="stat-cpu">-</div>
                <div class="stat-label">CPU</div>
            </div>
            <div class="stat-card">
                <div class="stat-icon">🐳</div>
                <div class="stat-value" id="stat-docker">-</div>
                <div class="stat-label">Containers</div>
            </div>
            <div class="stat-card">
                <div class="stat-icon">📊</div>
                <div class="stat-value" id="stat-tests">-</div>
                <div class="stat-label">Tests Today</div>
            </div>
        </div>
        
        <!-- Main Grid -->
        <div class="main-grid">
            <!-- Runners Section -->
            <div class="section">
                <div class="section-header">
                    <div class="section-title">🏃 Test Runners</div>
                    <span style="color: var(--text-muted); font-size: 0.8rem;">
                        Click a runner to see logs
                    </span>
                </div>
                <div class="section-body">
                    <div class="runners-list" id="runners-list">
                        <!-- Runners loaded here -->
                    </div>
                </div>
            </div>
            
            <!-- Right Panel -->
            <div class="right-panel">
                <!-- System Monitor -->
                <div class="section">
                    <div class="section-header">
                        <div class="section-title">📊 System Monitor</div>
                    </div>
                    <div class="system-chart">
                        <canvas id="systemChart"></canvas>
                    </div>
                    <div class="system-stats">
                        <div class="sys-stat">
                            <div class="sys-stat-label">CPU Usage</div>
                            <div class="sys-stat-value" id="sys-cpu">--%</div>
                            <div class="sys-stat-bar">
                                <div class="sys-stat-fill" id="sys-cpu-bar" style="width: 0%; background: var(--accent-fire);"></div>
                            </div>
                        </div>
                        <div class="sys-stat">
                            <div class="sys-stat-label">Memory</div>
                            <div class="sys-stat-value" id="sys-memory">--%</div>
                            <div class="sys-stat-bar">
                                <div class="sys-stat-fill" id="sys-memory-bar" style="width: 0%; background: var(--accent-blue);"></div>
                            </div>
                        </div>
                        <div class="sys-stat">
                            <div class="sys-stat-label">Disk</div>
                            <div class="sys-stat-value" id="sys-disk">--%</div>
                            <div class="sys-stat-bar">
                                <div class="sys-stat-fill" id="sys-disk-bar" style="width: 0%; background: var(--accent-purple);"></div>
                            </div>
                        </div>
                        <div class="sys-stat">
                            <div class="sys-stat-label">Docker</div>
                            <div class="sys-stat-value" id="sys-docker">- containers</div>
                        </div>
                    </div>
                </div>
                
                <!-- History -->
                <div class="section">
                    <div class="section-header">
                        <div class="section-title">📜 Test History</div>
                    </div>
                    <div class="history-list" id="history-list">
                        <div style="padding: 2rem; text-align: center; color: var(--text-muted);">
                            No tests run yet
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    
    <footer class="footer">
        🔥 ЖАР Runner Dashboard v2.0 • 📅 Build: 01.12.2025 • Made with ❤️ in Bulgaria
    </footer>
    
    <div class="toast-container" id="toast-container"></div>
    
    <!-- Settings Modal -->
    <div class="modal-overlay" id="settings-modal" onclick="if(event.target === this) toggleSettings()">
        <div class="modal">
            <div class="modal-header">
                <h3>⚙️ Runner Settings</h3>
                <button class="modal-close" onclick="toggleSettings()">✕</button>
            </div>
            <div class="modal-body">
                <div class="setting-group">
                    <label class="setting-label">
                        <input type="checkbox" id="setting-sequential" onchange="updateSettings()">
                        <span>🔄 Sequential Mode</span>
                    </label>
                    <p class="setting-desc">Run tests one by one to save RAM</p>
                </div>
                
                <div class="setting-group">
                    <label class="setting-label">Max Parallel Runners</label>
                    <input type="range" id="setting-parallel" min="1" max="5" value="1" onchange="updateSettings()">
                    <span id="parallel-value">1</span>
                </div>
                
                <div class="setting-group">
                    <label class="setting-label">
                        <input type="checkbox" id="setting-cleanup" onchange="updateSettings()">
                        <span>🧹 Auto Cleanup</span>
                    </label>
                    <p class="setting-desc">Clean containers after tests</p>
                </div>
                
                <div class="setting-group">
                    <h4>📊 Resource Limits</h4>
                    <div class="resource-table">
                        <div class="resource-row">
                            <span>🐍 Python</span>
                            <span>1 CPU / 512MB RAM</span>
                        </div>
                        <div class="resource-row">
                            <span>🦀 Rust</span>
                            <span>1.5 CPU / 1GB RAM</span>
                        </div>
                        <div class="resource-row">
                            <span>🔗 Integration</span>
                            <span>1 CPU / 512MB RAM</span>
                        </div>
                        <div class="resource-row">
                            <span>📊 Benchmark</span>
                            <span>2 CPU / 1GB RAM</span>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    
    <!-- Queue Indicator -->
    <div class="queue-indicator" id="queue-indicator" style="display: none;">
        <div class="queue-icon">📋</div>
        <div class="queue-info">
            <span class="queue-title">Queue</span>
            <span class="queue-count" id="queue-count">0</span>
        </div>
        <button class="queue-clear" onclick="clearQueue()">✕</button>
    </div>
    
    <script>
        const API = '';
        let systemChart;
        let activeLogPanel = null;
        
        // Initialize
        document.addEventListener('DOMContentLoaded', () => {
            initChart();
            loadRunners();
            loadSystemStats();
            loadHistory();
            updateTime();
            
            setInterval(updateTime, 1000);
            setInterval(loadRunners, 5000);
            setInterval(loadSystemStats, 3000);
            setInterval(loadHistory, 10000);
        });
        
        function updateTime() {
            const now = new Date();
            document.getElementById('current-time').textContent = 
                now.toLocaleDateString('bg-BG') + ' ' + now.toLocaleTimeString('bg-BG');
        }
        
        function showToast(message, type = 'info') {
            const container = document.getElementById('toast-container');
            const toast = document.createElement('div');
            toast.className = 'toast ' + type;
            
            const icons = { success: '✅', error: '❌', info: 'ℹ️' };
            toast.innerHTML = `
                <span class="toast-icon">${icons[type]}</span>
                <span class="toast-message">${message}</span>
            `;
            
            container.appendChild(toast);
            setTimeout(() => toast.classList.add('show'), 10);
            setTimeout(() => {
                toast.classList.remove('show');
                setTimeout(() => toast.remove(), 300);
            }, 4000);
        }
        
        function initChart() {
            const ctx = document.getElementById('systemChart').getContext('2d');
            systemChart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: [],
                    datasets: [{
                        label: 'CPU',
                        data: [],
                        borderColor: '#ff6b35',
                        backgroundColor: 'rgba(255, 107, 53, 0.1)',
                        fill: true,
                        tension: 0.4
                    }, {
                        label: 'Memory',
                        data: [],
                        borderColor: '#3b82f6',
                        backgroundColor: 'rgba(59, 130, 246, 0.1)',
                        fill: true,
                        tension: 0.4
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: true,
                            position: 'top',
                            labels: { color: '#8888a0', font: { size: 10 } }
                        }
                    },
                    scales: {
                        x: { display: false },
                        y: { 
                            min: 0, 
                            max: 100,
                            ticks: { color: '#8888a0', font: { size: 10 } },
                            grid: { color: '#2a2a3a' }
                        }
                    }
                }
            });
        }
        
        async function loadRunners() {
            try {
                const response = await fetch(API + '/api/runners');
                const runners = await response.json();
                
                let runningCount = 0;
                const list = document.getElementById('runners-list');
                
                list.innerHTML = runners.map(runner => {
                    if (runner.running) runningCount++;
                    const statusClass = runner.running ? 'running' : (runner.status === 'failed' ? 'failed' : '');
                    
                    return `
                        <div class="runner-card ${statusClass}" data-id="${runner.id}">
                            <div class="runner-main">
                                <div class="runner-icon" style="border: 2px solid ${runner.color}">${runner.icon}</div>
                                <div class="runner-info">
                                    <div class="runner-name">${runner.name}</div>
                                    <div class="runner-desc">${runner.description}</div>
                                    <div class="runner-meta">⏱️ ${runner.estimated_time || '?'}</div>
                                </div>
                                <div class="runner-status">
                                    <span class="status-badge ${runner.status}">${runner.status}</span>
                                </div>
                            </div>
                            <div class="runner-actions">
                                <button class="btn btn-start" onclick="startRunner('${runner.id}')" ${runner.running ? 'disabled' : ''}>
                                    ▶️ Start
                                </button>
                                <button class="btn btn-stop" onclick="stopRunner('${runner.id}')" ${!runner.running ? 'disabled' : ''}>
                                    ⏹️ Stop
                                </button>
                                <button class="btn btn-logs" onclick="toggleLogs('${runner.id}')">
                                    📜 Logs
                                </button>
                            </div>
                            <div class="logs-panel" id="logs-${runner.id}"></div>
                        </div>
                    `;
                }).join('');
                
                document.getElementById('stat-running').textContent = runningCount;
                
            } catch (error) {
                console.error('Error loading runners:', error);
            }
        }
        
        async function loadSystemStats() {
            try {
                const response = await fetch(API + '/api/system');
                const stats = await response.json();
                
                // Update stats cards
                document.getElementById('stat-cpu').textContent = stats.current.cpu_percent + '%';
                document.getElementById('stat-memory').textContent = stats.current.memory_percent + '%';
                document.getElementById('stat-docker').textContent = stats.current.docker_containers;
                
                // Update system panel
                document.getElementById('sys-cpu').textContent = stats.current.cpu_percent + '%';
                document.getElementById('sys-cpu-bar').style.width = stats.current.cpu_percent + '%';
                
                document.getElementById('sys-memory').textContent = stats.current.memory_percent + '%';
                document.getElementById('sys-memory-bar').style.width = stats.current.memory_percent + '%';
                
                document.getElementById('sys-disk').textContent = stats.current.disk_percent + '%';
                document.getElementById('sys-disk-bar').style.width = stats.current.disk_percent + '%';
                
                document.getElementById('sys-docker').textContent = stats.current.docker_containers + ' containers';
                
                // Update chart
                const history = stats.history || [];
                systemChart.data.labels = history.map((_, i) => i);
                systemChart.data.datasets[0].data = history.map(h => h.cpu_percent);
                systemChart.data.datasets[1].data = history.map(h => h.memory_percent);
                systemChart.update('none');
                
            } catch (error) {
                console.error('Error loading system stats:', error);
            }
        }
        
        async function loadHistory() {
            try {
                const response = await fetch(API + '/api/history');
                const history = await response.json();
                
                const list = document.getElementById('history-list');
                
                if (history.length === 0) {
                    list.innerHTML = '<div style="padding: 2rem; text-align: center; color: var(--text-muted);">No tests run yet</div>';
                    return;
                }
                
                document.getElementById('stat-tests').textContent = history.length;
                
                list.innerHTML = history.slice().reverse().map(item => {
                    const duration = item.duration ? Math.round(item.duration) + 's' : '-';
                    const time = new Date(item.started).toLocaleTimeString('bg-BG');
                    
                    return `
                        <div class="history-item">
                            <span class="history-icon">${item.status === 'success' ? '✅' : '❌'}</span>
                            <div class="history-info">
                                <div class="history-name">${item.runner_name}</div>
                                <div class="history-time">${time}</div>
                            </div>
                            <span class="history-status ${item.status}">${item.status}</span>
                            <span class="history-duration">${duration}</span>
                        </div>
                    `;
                }).join('');
                
            } catch (error) {
                console.error('Error loading history:', error);
            }
        }
        
        async function startRunner(id) {
            showToast('Starting ' + id + '...', 'info');
            try {
                const response = await fetch(API + '/api/runners/' + id + '/start', { method: 'POST' });
                const result = await response.json();
                
                if (result.success) {
                    showToast(result.message, 'success');
                    setTimeout(loadRunners, 1000);
                } else {
                    showToast(result.error, 'error');
                }
            } catch (error) {
                showToast('Error: ' + error.message, 'error');
            }
        }
        
        async function stopRunner(id) {
            try {
                const response = await fetch(API + '/api/runners/' + id + '/stop', { method: 'POST' });
                const result = await response.json();
                
                if (result.success) {
                    showToast(result.message, 'success');
                    setTimeout(loadRunners, 1000);
                } else {
                    showToast(result.error, 'error');
                }
            } catch (error) {
                showToast('Error: ' + error.message, 'error');
            }
        }
        
        async function toggleLogs(id) {
            const panel = document.getElementById('logs-' + id);
            
            if (activeLogPanel && activeLogPanel !== panel) {
                activeLogPanel.classList.remove('active');
            }
            
            panel.classList.toggle('active');
            activeLogPanel = panel.classList.contains('active') ? panel : null;
            
            if (panel.classList.contains('active')) {
                await loadLogs(id);
            }
        }
        
        async function loadLogs(id) {
            try {
                const response = await fetch(API + '/api/runners/' + id + '/logs');
                const data = await response.json();
                
                const panel = document.getElementById('logs-' + id);
                
                if (data.logs.length === 0) {
                    panel.innerHTML = '<div class="log-line"><span class="log-text">No logs available</span></div>';
                } else {
                    panel.innerHTML = data.logs.map(log => {
                        const time = log.time ? new Date(log.time).toLocaleTimeString('bg-BG') : '';
                        const isError = log.text.toLowerCase().includes('error') || log.text.toLowerCase().includes('fail');
                        const isSuccess = log.text.toLowerCase().includes('success') || log.text.toLowerCase().includes('passed');
                        
                        return `
                            <div class="log-line">
                                <span class="log-time">${time}</span>
                                <span class="log-text ${isError ? 'error' : ''} ${isSuccess ? 'success' : ''}">${log.text}</span>
                            </div>
                        `;
                    }).join('');
                }
                
                panel.scrollTop = panel.scrollHeight;
                
            } catch (error) {
                console.error('Error loading logs:', error);
            }
        }
        
        async function runAllTests() {
            showToast('Starting all test runners...', 'info');
            try {
                const response = await fetch(API + '/api/run-all', { method: 'POST' });
                const result = await response.json();
                
                if (result.success) {
                    showToast(result.message, 'success');
                    setTimeout(loadRunners, 2000);
                } else {
                    showToast(result.error, 'error');
                }
            } catch (error) {
                showToast('Error: ' + error.message, 'error');
            }
        }
        
        function refreshAll() {
            loadRunners();
            loadSystemStats();
            loadHistory();
            loadQueue();
            loadSettings();
            showToast('Refreshed!', 'success');
        }
        
        // Settings
        function toggleSettings() {
            const modal = document.getElementById('settings-modal');
            modal.classList.toggle('show');
            if (modal.classList.contains('show')) {
                loadSettings();
            }
        }
        
        async function loadSettings() {
            try {
                const response = await fetch(API + '/api/settings');
                const data = await response.json();
                
                document.getElementById('setting-sequential').checked = data.sequential_mode;
                document.getElementById('setting-parallel').value = data.max_parallel;
                document.getElementById('parallel-value').textContent = data.max_parallel;
                document.getElementById('setting-cleanup').checked = data.auto_cleanup;
            } catch (error) {
                console.error('Error loading settings:', error);
            }
        }
        
        async function updateSettings() {
            const settings = {
                sequential_mode: document.getElementById('setting-sequential').checked,
                max_parallel: parseInt(document.getElementById('setting-parallel').value),
                auto_cleanup: document.getElementById('setting-cleanup').checked
            };
            
            document.getElementById('parallel-value').textContent = settings.max_parallel;
            
            try {
                const response = await fetch(API + '/api/settings', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(settings)
                });
                const result = await response.json();
                
                if (result.success) {
                    showToast('Settings updated', 'success');
                }
            } catch (error) {
                showToast('Error updating settings', 'error');
            }
        }
        
        // Queue
        async function loadQueue() {
            try {
                const response = await fetch(API + '/api/queue');
                const data = await response.json();
                
                const indicator = document.getElementById('queue-indicator');
                const count = document.getElementById('queue-count');
                
                if (data.queue.length > 0) {
                    indicator.style.display = 'flex';
                    count.textContent = data.queue.length;
                } else {
                    indicator.style.display = 'none';
                }
            } catch (error) {
                console.error('Error loading queue:', error);
            }
        }
        
        async function clearQueue() {
            try {
                await fetch(API + '/api/queue/clear', { method: 'POST' });
                showToast('Queue cleared', 'success');
                loadQueue();
            } catch (error) {
                showToast('Error clearing queue', 'error');
            }
        }
        
        // Initialize settings and queue
        loadSettings();
        setInterval(loadQueue, 3000);
    </script>
</body>
</html>
'''


# ═══════════════════════════════════════════════════════════════════════════════
# Routes
# ═══════════════════════════════════════════════════════════════════════════════

@app.route('/')
def index():
    """Serve the dashboard."""
    return render_template_string(DASHBOARD_HTML)


@app.route('/api/runners')
def api_runners():
    """Get all runners status."""
    runners = []
    for runner_id in RUNNERS:
        status = get_runner_status(runner_id)
        runners.append(status)
    return jsonify(runners)


@app.route('/api/runners/<runner_id>')
def api_runner(runner_id: str):
    """Get specific runner status."""
    return jsonify(get_runner_status(runner_id))


@app.route('/api/runners/<runner_id>/start', methods=['POST'])
def api_start_runner(runner_id: str):
    """Start a runner."""
    return jsonify(run_runner(runner_id))


@app.route('/api/runners/<runner_id>/stop', methods=['POST'])
def api_stop_runner(runner_id: str):
    """Stop a runner."""
    return jsonify(stop_runner(runner_id))


@app.route('/api/runners/<runner_id>/logs')
def api_runner_logs(runner_id: str):
    """Get runner logs."""
    logs = list(runner_logs.get(runner_id, []))
    return jsonify({"logs": logs[-100:]})


@app.route('/api/runners/<runner_id>/results')
def api_runner_results(runner_id: str):
    """Get runner test results."""
    return jsonify(get_test_results(runner_id))


@app.route('/api/system')
def api_system():
    """Get system statistics."""
    return jsonify({
        "current": get_system_stats(),
        "history": list(system_stats)
    })


@app.route('/api/history')
def api_history():
    """Get test history."""
    return jsonify(test_history)


@app.route('/api/run-all', methods=['POST'])
def api_run_all():
    """Run all test runners."""
    return jsonify(run_all_tests())


@app.route('/api/queue')
def api_queue():
    """Get current queue status."""
    return jsonify({
        "queue": list(test_queue),
        "running": queue_running,
        "sequential_mode": settings["sequential_mode"],
        "max_parallel": settings["max_parallel"]
    })


@app.route('/api/queue/add/<runner_id>', methods=['POST'])
def api_queue_add(runner_id: str):
    """Add runner to queue."""
    return jsonify(add_to_queue(runner_id))


@app.route('/api/queue/clear', methods=['POST'])
def api_queue_clear():
    """Clear the queue."""
    with queue_lock:
        test_queue.clear()
    return jsonify({"success": True, "message": "Queue cleared"})


@app.route('/api/settings', methods=['GET', 'POST'])
def api_settings():
    """Get or update settings."""
    if request.method == 'POST':
        data = request.get_json()
        if 'sequential_mode' in data:
            settings['sequential_mode'] = bool(data['sequential_mode'])
        if 'max_parallel' in data:
            settings['max_parallel'] = max(1, min(5, int(data['max_parallel'])))
        if 'auto_cleanup' in data:
            settings['auto_cleanup'] = bool(data['auto_cleanup'])
        return jsonify({"success": True, "settings": settings})
    
    return jsonify(settings)


@app.route('/api/status')
def api_status():
    """Get dashboard status."""
    return jsonify({
        "status": "online",
        "version": "2.0.0",
        "build_date": "01.12.2025",
        "runners": len(RUNNERS),
        "project_root": str(PROJECT_ROOT),
        "queue_length": len(test_queue),
        "sequential_mode": settings["sequential_mode"]
    })


# ═══════════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == '__main__':
    print("═══════════════════════════════════════════════════════════════════════════════")
    print("🔥 ЖАР Runner Dashboard v2.0")
    print("📅 Build: 01.12.2025")
    print("═══════════════════════════════════════════════════════════════════════════════")
    print(f"📁 Project: {PROJECT_ROOT}")
    print(f"🏃 Runners: {len(RUNNERS)}")
    print("═══════════════════════════════════════════════════════════════════════════════")
    print("🌐 Dashboard: http://localhost:9000")
    print("═══════════════════════════════════════════════════════════════════════════════")
    
    app.run(host='0.0.0.0', port=9000, debug=True, threaded=True)
