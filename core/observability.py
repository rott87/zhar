"""
Observability for Python VM with OpenTelemetry.

Provides spans for compile/run, labels for module/size,
metrics aggregation, and canary gates for EDA test stand.
"""
from __future__ import annotations

import os
import time
from typing import Any, Dict, Optional
from contextlib import contextmanager

try:
    from opentelemetry import trace
    from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.instrumentation.auto_instrumentation import sitecustomize
    OTEL_AVAILABLE = True
except ImportError:
    OTEL_AVAILABLE = False
    trace = None

try:
    from prometheus_client import Counter, Histogram, Gauge, CollectorRegistry, generate_latest
    PROMETHEUS_AVAILABLE = True
except ImportError:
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
    
    def get_metrics(self) -> str:
        """Get Prometheus metrics."""
        if not self.enable_prometheus:
            return ""
        return generate_latest().decode('utf-8')


# Global observability instance
_observability: Optional[Observability] = None


def get_observability() -> Observability:
    """Get global observability instance."""
    global _observability
    if _observability is None:
        enable_otel = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT") is not None
        enable_prometheus = os.getenv("PROMETHEUS_ENABLED", "true").lower() == "true"
        _observability = Observability(enable_otel=enable_otel, enable_prometheus=enable_prometheus)
    return _observability

