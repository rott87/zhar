"""Observability helpers for ЖАР (Python)."""

from __future__ import annotations

import os
import time
from contextlib import contextmanager
from typing import Any, Dict, Iterator, Optional

try:
    import zhar_core  # type: ignore

    _HAS_RUST_OBS = hasattr(zhar_core, "Observability")
except ImportError:  # pragma: no cover - optional dependency
    zhar_core = None  # type: ignore
    _HAS_RUST_OBS = False

try:
    from opentelemetry import trace
    from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor
    from opentelemetry.sdk.resources import Resource

    OTEL_AVAILABLE = True
except ImportError:  # pragma: no cover - optional dependency
    OTEL_AVAILABLE = False
    trace = None

try:
    from prometheus_client import Counter, Histogram, Gauge, generate_latest

    PROMETHEUS_AVAILABLE = True
except ImportError:  # pragma: no cover - optional dependency
    PROMETHEUS_AVAILABLE = False
    Counter = None
    Histogram = None
    Gauge = None


class Observability:
    """Observability for Python VM with OpenTelemetry and Prometheus."""
    
    def __init__(self, enable_otel: bool = True, enable_prometheus: bool = True):
        """Initialize observability."""
        self.enable_otel = enable_otel and OTEL_AVAILABLE
        self.enable_prometheus = enable_prometheus and PROMETHEUS_AVAILABLE
        self._rust = None
        if _HAS_RUST_OBS:
            try:
                self._rust = zhar_core.Observability()  # type: ignore[attr-defined]
            except Exception:  # pragma: no cover - fallback silently
                self._rust = None
        
        # Initialize OpenTelemetry
        if self.enable_otel:
            self._init_otel()
        
        # Initialize Prometheus metrics
        if self.enable_prometheus:
            self._init_prometheus()
    
    def _init_otel(self):
        """Initialize OpenTelemetry."""
        if not OTEL_AVAILABLE:
            return
        
        # Get OTLP endpoint from environment
        otlp_endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317")
        
        # Create resource
        resource = Resource.create({
            "service.name": "zhar-vm",
            "service.version": "2.1.0",
        })
        
        # Create tracer provider
        provider = TracerProvider(resource=resource)
        
        # Add OTLP exporter
        otlp_exporter = OTLPSpanExporter(endpoint=otlp_endpoint, insecure=True)
        provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
        
        # Set global tracer provider
        trace.set_tracer_provider(provider)
        
        self.tracer = trace.get_tracer(__name__)
    
    def _init_prometheus(self):
        """Initialize Prometheus metrics."""
        if not PROMETHEUS_AVAILABLE:
            return
        
        # Create metrics
        self.compile_counter = Counter(
            'zhar_vm_compile_total',
            'Total number of compilations',
            ['module', 'status']
        )
        
        self.compile_latency = Histogram(
            'zhar_vm_compile_latency_seconds',
            'Compilation latency',
            ['module']
        )
        
        self.run_counter = Counter(
            'zhar_vm_run_total',
            'Total number of runs',
            ['module', 'status']
        )
        
        self.run_latency = Histogram(
            'zhar_vm_run_latency_seconds',
            'Run latency',
            ['module']
        )
        
        self.module_size = Gauge(
            'zhar_vm_module_size_bytes',
            'Module size in bytes',
            ['module']
        )
        
        self.p95_latency = Histogram(
            'zhar_vm_p95_latency_seconds',
            'P95 latency',
            ['operation']
        )
    
    @contextmanager
    def compile_span(self, module: str, size: int):
        """Create span for compilation."""
        if self.enable_otel:
            with self.tracer.start_as_current_span("compile") as span:
                span.set_attribute("module", module)
                span.set_attribute("size", size)
                yield span
        else:
            yield None
    
    @contextmanager
    def run_span(self, module: str, size: int):
        """Create span for execution."""
        if self.enable_otel:
            with self.tracer.start_as_current_span("run") as span:
                span.set_attribute("module", module)
                span.set_attribute("size", size)
                yield span
        else:
            yield None
    
    def record_compile(self, module: str, size: int, latency: float, status: str = "success"):
        """Record compilation metrics."""
        if self.enable_prometheus:
            self.compile_counter.labels(module=module, status=status).inc()
            self.compile_latency.labels(module=module).observe(latency)
            self.module_size.labels(module=module).set(size)
    
    def record_run(self, module: str, size: int, latency: float, status: str = "success"):
        """Record execution metrics."""
        if self.enable_prometheus:
            self.run_counter.labels(module=module, status=status).inc()
            self.run_latency.labels(module=module).observe(latency)
            self.p95_latency.labels(operation="run").observe(latency)
        if self._rust:
            self._rust.observe_latency(module, latency)
    
    def get_metrics(self) -> str:
        """Get Prometheus metrics."""
        if not self.enable_prometheus:
            return ""
        return generate_latest().decode('utf-8')

    # ---- New unified API ----
    def log(self, level: str, data: Dict[str, Any]) -> None:
        if self._rust:
            self._rust.log(level, str(data), data)
            return
        print(f"[{level}] {data}")

    def inc_metric(self, name: str, value: float = 1.0) -> None:
        if self._rust:
            self._rust.inc_metric(name, value)
            return
        if self.enable_prometheus:
            self.run_counter.labels(module=name, status="custom").inc(value)

    def observe_latency_metric(self, name: str, seconds: float) -> None:
        if self._rust:
            self._rust.observe_latency(name, seconds)
            return
        if self.enable_prometheus:
            self.run_latency.labels(module=name).observe(seconds)


@contextmanager
def observe(name: str, context: Optional[Dict[str, Any]] = None) -> Iterator[None]:
    """Context manager за наблюдение на блок."""
    obs = get_observability()
    start = time.perf_counter()
    status = "success"
    try:
        obs.log("info", {"event": "start", "span": name, "context": context or {}})
        yield
    except Exception:
        status = "error"
        obs.log("error", {"event": "error", "span": name, "context": context or {}})
        raise
    finally:
        duration = time.perf_counter() - start
        obs.observe_latency_metric(name, duration)
        obs.log(
            "info",
            {
                "event": "end",
                "span": name,
                "duration_sec": duration,
                "status": status,
            },
        )


def log(level: str, data: Dict[str, Any]) -> None:
    """Структуриран лог."""
    get_observability().log(level, data)


def inc_metric(name: str, labels: Optional[Dict[str, str]] = None, value: float = 1.0) -> None:
    """Инкрементира counter метрика."""
    payload = {"labels": labels or {}, "value": value}
    get_observability().inc_metric(name, value)
    # също логваме за visibility
    get_observability().log("debug", {"metric": name, **payload})


# Global observability instance
_observability: Optional[Observability] = None


def get_observability() -> Observability:
    """Get global observability instance."""
    global _observability
    if _observability is None:
        enable_otel = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT") is not None
        enable_prometheus = os.getenv("PROMETHEUS_ENABLED", "true").lower() == "true"
        _observability = Observability(
            enable_otel=enable_otel,
            enable_prometheus=enable_prometheus,
        )
    return _observability

