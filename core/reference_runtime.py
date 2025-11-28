from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence

from .compiler import compile_source_to_vm
from .exceptions import ZharException, ZharSourceLocation
from .vm import VM

CORE_API_VERSION = 3
ENGINE_NAME = "reference-runtime"
ENGINE_VERSION = "3.0.0"


@dataclass
class ExecutionResult:
    success: bool
    diagnostics: List[Dict[str, Any]]
    result: Any | None
    version: str
    core_api: int
    engine: str

    def as_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "diagnostics": self.diagnostics,
            "result": self.result,
            "version": self.version,
            "core_api": self.core_api,
            "engine": self.engine,
        }


def get_core_capabilities() -> Dict[str, Any]:
    return {
        "engine_name": ENGINE_NAME,
        "engine_version": ENGINE_VERSION,
        "core_api_version": CORE_API_VERSION,
        "supports_features": ["safe"],
    }


def compile_and_run(
    source: str,
    *,
    module_name: str = "main",
    execution_mode: str = "safe",
    features: Sequence[str] | None = None,
) -> Dict[str, Any]:
    diagnostics: List[Dict[str, Any]] = []
    features = list(features or [])

    try:
        bytecode = compile_source_to_vm(
            source,
            filename=module_name,
            strict_types=True,
            use_frontend_backend=True,
            optimize=execution_mode != "safe",
        )
    except ZharException as exc:
        diagnostics.append(_diagnostic_from_exception(exc))
        return ExecutionResult(
            success=False,
            diagnostics=diagnostics,
            result=None,
            version=f"{ENGINE_NAME}/{ENGINE_VERSION}",
            core_api=CORE_API_VERSION,
            engine=ENGINE_NAME,
        ).as_dict()
    except Exception as exc:
        diagnostics.append(_diagnostic_from_exception(exc, code="INTERNAL_ERROR"))
        return ExecutionResult(
            success=False,
            diagnostics=diagnostics,
            result=None,
            version=f"{ENGINE_NAME}/{ENGINE_VERSION}",
            core_api=CORE_API_VERSION,
            engine=ENGINE_NAME,
        ).as_dict()

    vm = VM()
    vm.optimization_enabled = execution_mode != "safe"
    if execution_mode == "performance":
        vm.enable_profiling()
    else:
        vm.disable_profiling()

    try:
        result = vm.run_module(bytecode)
        return ExecutionResult(
            success=True,
            diagnostics=diagnostics,
            result=result,
            version=f"{ENGINE_NAME}/{ENGINE_VERSION}",
            core_api=CORE_API_VERSION,
            engine=ENGINE_NAME,
        ).as_dict()
    except ZharException as exc:
        diagnostics.append(_diagnostic_from_exception(exc))
        return ExecutionResult(
            success=False,
            diagnostics=diagnostics,
            result=None,
            version=f"{ENGINE_NAME}/{ENGINE_VERSION}",
            core_api=CORE_API_VERSION,
            engine=ENGINE_NAME,
        ).as_dict()
    except Exception as exc:
        diagnostics.append(_diagnostic_from_exception(exc, code="RUNTIME_ERROR"))
        return ExecutionResult(
            success=False,
            diagnostics=diagnostics,
            result=None,
            version=f"{ENGINE_NAME}/{ENGINE_VERSION}",
            core_api=CORE_API_VERSION,
            engine=ENGINE_NAME,
        ).as_dict()


def _diagnostic_from_exception(
    exc: Exception, *, code: str | None = None
) -> Dict[str, Any]:
    location: Optional[ZharSourceLocation] = None
    if isinstance(exc, ZharException):
        location = exc.location
        code = code or exc.error_code

    line = location.line if location else 0
    column = location.column if location else 0
    message = getattr(exc, "message", str(exc))
    message_bg = getattr(exc, "message", str(exc))

    return {
        "code": code or "E9999",
        "message": message,
        "message_bg": message_bg,
        "line": line,
        "column": column,
        "length": 0,
        "suggestion": (
            exc.hints[0] if isinstance(exc, ZharException) and exc.hints else None
        ),
    }
