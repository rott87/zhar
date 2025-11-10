# Metrics Storage Guide

This document describes the persistent metrics storage system for ЖАР.

## Overview

The metrics storage system provides:
- **Persistent storage** - Metrics are saved to disk automatically
- **Historical data** - Full history of metrics over time
- **Auto-save** - Automatic saving at configurable intervals
- **Latest snapshot** - Always available latest metrics summary

## Storage Location

Metrics are stored in `data/metrics/` directory:
- `metrics_summary_YYYYMMDD_HHMMSS.json` - Timestamped summary files
- `metrics_history_YYYYMMDD_HHMMSS.json` - Timestamped detailed history
- `metrics_latest.json` - Latest metrics summary (always overwritten)

## Usage

### Automatic Saving

```python
from zhar_lib.metrics import get_metrics_collector

# Get collector with auto-save enabled (default: every 5 minutes)
collector = get_metrics_collector(auto_save=True, save_interval=300)

# Metrics are automatically saved every 5 minutes
```

### Manual Saving

```python
from zhar_lib.metrics import get_metrics_collector

collector = get_metrics_collector()

# Save metrics manually
summary_file = collector.save_metrics()
print(f"Metrics saved to: {summary_file}")
```

### Custom Storage Directory

```python
from pathlib import Path
from zhar_lib.metrics import get_metrics_collector

# Use custom storage directory
collector = get_metrics_collector(storage_dir=Path("/custom/path/metrics"))
```

### Command Line Tool

```bash
# Save metrics once
python scripts/save_metrics.py --once

# Save metrics every 60 seconds
python scripts/save_metrics.py --interval 60

# Use custom storage directory
python scripts/save_metrics.py --storage-dir /custom/path/metrics
```

## Metrics Structure

### Summary File (`metrics_summary_*.json`)

```json
{
  "performance": {
    "p50_latency_ms": 10.5,
    "p95_latency_ms": 25.3,
    "p99_latency_ms": 50.1,
    "cpu_usage_percent": 15.2,
    "ram_usage_mb": 512.0,
    "queue_lag_ms": 0.0
  },
  "stability": {
    "crash_count": 0,
    "error_count": 5,
    "total_requests": 1000,
    "crash_free_rate": 100.0,
    "error_budget_remaining": 9.5
  },
  "sla_checks": {
    "performance": {
      "p95_latency_ok": true,
      "cpu_budget_ok": true,
      "ram_budget_ok": true,
      "all_ok": true
    },
    "stability": {
      "crash_free_ok": true,
      "error_budget_ok": true,
      "all_ok": true
    }
  },
  "timestamp": "2025-11-10T12:00:00"
}
```

### History File (`metrics_history_*.json`)

```json
{
  "latency_history": [10.5, 12.3, 15.2, ...],
  "error_history": [
    {
      "type": "ValueError",
      "component": "parser",
      "timestamp": "2025-11-10T12:00:00"
    }
  ],
  "crash_history": [
    {
      "component": "vm",
      "error": "Out of memory",
      "timestamp": "2025-11-10T12:00:00"
    }
  ],
  "performance_history": [
    {
      "p50_latency_ms": 10.5,
      "p95_latency_ms": 25.3,
      "p99_latency_ms": 50.1,
      "cpu_usage_percent": 15.2,
      "ram_usage_mb": 512.0,
      "queue_lag_ms": 0.0,
      "timestamp": "2025-11-10T12:00:00"
    }
  ],
  "stability_history": [
    {
      "crash_count": 0,
      "error_count": 5,
      "total_requests": 1000,
      "crash_free_rate": 100.0,
      "error_budget_remaining": 9.5,
      "timestamp": "2025-11-10T12:00:00"
    }
  ],
  "code_quality_history": [
    {
      "static_analysis_errors": 0,
      "static_analysis_warnings": 5,
      "critical_issues": 0,
      "high_issues": 0,
      "coverage_percentage": 85.5,
      "unit_coverage": 80.0,
      "critical_paths_coverage": 90.0,
      "timestamp": "2025-11-10T12:00:00"
    }
  ],
  "start_time": "2025-11-10T10:00:00",
  "timestamp": "2025-11-10T12:00:00"
}
```

## Loading Metrics

Metrics are automatically loaded when the collector is initialized:

```python
from zhar_lib.metrics import get_metrics_collector

# Metrics are automatically loaded from latest file
collector = get_metrics_collector()

# Get summary
summary = collector.get_metrics_summary()
print(f"P95 Latency: {summary['performance']['p95_latency_ms']} ms")
```

## Snapshot Recording

Record snapshots of metrics at specific points:

```python
from zhar_lib.metrics import get_metrics_collector

collector = get_metrics_collector()

# Record performance snapshot
collector.record_performance_snapshot()

# Record stability snapshot
collector.record_stability_snapshot()

# Record code quality snapshot
from zhar_lib.metrics import CodeQualityChecker
checker = CodeQualityChecker()
quality_metrics = checker.run_static_analysis()
collector.record_code_quality_snapshot(quality_metrics)
```

## Integration

### CI/CD Integration

```yaml
# .github/workflows/metrics.yml
- name: Save metrics
  run: |
    python scripts/save_metrics.py --once
```

### Periodic Saving

```bash
# Cron job to save metrics every hour
0 * * * * cd /path/to/zhar && python scripts/save_metrics.py --once
```

## Best Practices

1. **Regular Saving** - Save metrics at regular intervals (every 5-15 minutes)
2. **Snapshot Recording** - Record snapshots at important events (deployments, releases)
3. **Storage Management** - Clean up old metrics files periodically
4. **Backup** - Backup metrics directory regularly
5. **Monitoring** - Monitor metrics storage directory size

## Troubleshooting

### Metrics Not Saving

- Check storage directory permissions
- Verify auto_save is enabled
- Check save_interval is not too large

### Storage Directory Full

- Clean up old metrics files
- Increase storage capacity
- Reduce save_interval

### Metrics Not Loading

- Check if `metrics_latest.json` exists
- Verify JSON file format is valid
- Check file permissions

