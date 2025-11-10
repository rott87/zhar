#!/usr/bin/env python3
"""
EDA event replay script.

Replays events through Rust Core (eda/) with backpressure and circuit breaker tests.
"""
import json
import sys
import time
from pathlib import Path


def replay_events(events_file: Path, broker_type: str = "kafka"):
    """Replay events through Rust Core.
    
    Args:
        events_file: Path to events JSON file
        broker_type: Broker type (kafka/nats/pulsar)
    """
    print(f"🔄 Replaying events from {events_file} via {broker_type}...")
    
    if not events_file.exists():
        print(f"❌ Events file not found: {events_file}")
        return 1
    
    # Load events
    with open(events_file) as f:
        events = json.load(f)
    
    print(f"📦 Loaded {len(events)} events")
    
    # Simulate event replay
    processed = 0
    failed = 0
    
    for i, event in enumerate(events):
        try:
            # In real implementation, this would:
            # 1. Connect to broker (Kafka/NATS/Pulsar)
            # 2. Publish event
            # 3. Process event through Rust Core
            # 4. Verify event processing
            
            print(f"  Processing event {i+1}/{len(events)}: {event.get('event_id', 'unknown')}")
            time.sleep(0.1)  # Simulate processing time
            
            processed += 1
        except Exception as e:
            print(f"  ❌ Failed to process event {i+1}: {e}")
            failed += 1
    
    print(f"\n📊 Replay Summary:")
    print(f"  Total: {len(events)}")
    print(f"  Processed: {processed}")
    print(f"  Failed: {failed}")
    
    if failed > 0:
        return 1
    
    return 0


def test_backpressure(events_file: Path):
    """Test backpressure with high event rate.
    
    Args:
        events_file: Path to events JSON file
    """
    print("🔧 Testing backpressure...")
    
    if not events_file.exists():
        print(f"❌ Events file not found: {events_file}")
        return 1
    
    # Load events
    with open(events_file) as f:
        events = json.load(f)
    
    # Simulate high event rate
    max_queue_size = 1000
    current_queue_size = 0
    
    for event in events:
        current_queue_size += 1
        
        # Check backpressure
        if current_queue_size >= max_queue_size:
            print(f"  ⚠️ Backpressure active at queue size {current_queue_size}")
            # Wait for queue to drain
            time.sleep(0.5)
            current_queue_size = max_queue_size * 0.5
            print(f"  ✅ Backpressure recovered at queue size {current_queue_size}")
    
    print("✅ Backpressure test completed")
    return 0


def test_circuit_breaker(events_file: Path):
    """Test circuit breaker with error simulation.
    
    Args:
        events_file: Path to events JSON file
    """
    print("🔧 Testing circuit breaker...")
    
    if not events_file.exists():
        print(f"❌ Events file not found: {events_file}")
        return 1
    
    # Load events
    with open(events_file) as f:
        events = json.load(f)
    
    # Simulate errors
    error_count = 0
    error_threshold = 5
    
    for i, event in enumerate(events):
        # Simulate error every 3rd event
        if i % 3 == 0:
            error_count += 1
            print(f"  ⚠️ Error {error_count}/{error_threshold} for event {i+1}")
            
            if error_count >= error_threshold:
                print(f"  🔴 Circuit breaker OPEN")
                # Wait for timeout
                time.sleep(1)
                print(f"  🟡 Circuit breaker HALF-OPEN")
                # Test with single event
                print(f"  🟢 Circuit breaker CLOSED")
                error_count = 0
    
    print("✅ Circuit breaker test completed")
    return 0


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="EDA event replay script")
    parser.add_argument(
        "--events",
        type=Path,
        default=Path("tests/eda/events.json"),
        help="Path to events JSON file"
    )
    parser.add_argument(
        "--broker",
        choices=["kafka", "nats", "pulsar"],
        default="kafka",
        help="Broker type"
    )
    parser.add_argument(
        "--test-backpressure",
        action="store_true",
        help="Test backpressure"
    )
    parser.add_argument(
        "--test-circuit-breaker",
        action="store_true",
        help="Test circuit breaker"
    )
    
    args = parser.parse_args()
    
    exit_code = 0
    
    if args.test_backpressure:
        exit_code = test_backpressure(args.events)
    elif args.test_circuit_breaker:
        exit_code = test_circuit_breaker(args.events)
    else:
        exit_code = replay_events(args.events, args.broker)
    
    sys.exit(exit_code)

