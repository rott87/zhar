#!/usr/bin/env python3
"""
Script за записване на метриките на диск.

Използване:
    python scripts/save_metrics.py
    python scripts/save_metrics.py --interval 60  # Записване на всеки 60 секунди
    python scripts/save_metrics.py --once         # Записване веднъж и изход
"""
import sys
import time
import argparse
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from zhar_lib.metrics import get_metrics_collector


def main():
    parser = argparse.ArgumentParser(description="Save metrics to disk")
    parser.add_argument("--interval", type=int, default=300, help="Save interval in seconds (default: 300)")
    parser.add_argument("--once", action="store_true", help="Save once and exit")
    parser.add_argument("--storage-dir", type=Path, default=None, help="Storage directory for metrics")
    
    args = parser.parse_args()
    
    # Get metrics collector
    collector = get_metrics_collector(
        storage_dir=args.storage_dir,
        auto_save=not args.once,
        save_interval=args.interval
    )
    
    if args.once:
        # Save once and exit
        print("💾 Saving metrics...")
        summary_file = collector.save_metrics()
        print(f"✅ Metrics saved to: {summary_file}")
        
        # Print summary
        summary = collector.get_metrics_summary()
        print("\n📊 Metrics Summary:")
        print(f"  Performance:")
        print(f"    P50 Latency: {summary['performance']['p50_latency_ms']:.2f} ms")
        print(f"    P95 Latency: {summary['performance']['p95_latency_ms']:.2f} ms")
        print(f"    P99 Latency: {summary['performance']['p99_latency_ms']:.2f} ms")
        print(f"    CPU Usage: {summary['performance']['cpu_usage_percent']:.2f}%")
        print(f"    RAM Usage: {summary['performance']['ram_usage_mb']:.2f} MB")
        print(f"  Stability:")
        print(f"    Crash Count: {summary['stability']['crash_count']}")
        print(f"    Error Count: {summary['stability']['error_count']}")
        print(f"    Total Requests: {summary['stability']['total_requests']}")
        print(f"    Crash-free Rate: {summary['stability']['crash_free_rate']:.2f}%")
        print(f"    Error Budget Remaining: {summary['stability']['error_budget_remaining']:.2f}%")
    else:
        # Continuous saving
        print(f"💾 Starting metrics collector (save interval: {args.interval}s)...")
        print("Press Ctrl+C to stop")
        
        try:
            while True:
                time.sleep(args.interval)
                print("💾 Saving metrics...")
                summary_file = collector.save_metrics()
                print(f"✅ Metrics saved to: {summary_file}")
        except KeyboardInterrupt:
            print("\n🛑 Stopping metrics collector...")
            # Final save
            summary_file = collector.save_metrics()
            print(f"✅ Final metrics saved to: {summary_file}")


if __name__ == '__main__':
    main()

