"""Context builder for ЖАР AI assistant."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any, Dict, Optional


class ContextError(RuntimeError):
    pass


def collect_context(source: Optional[str] = None, filename: Optional[str] = None) -> Dict[str, Any]:
    """Collect AST, git diff, and runtime info for the assistant."""
    context: Dict[str, Any] = {
        "filename": filename,
    }

    if source:
        context["source_snippet"] = source[:2000]

    try:
        context["git"] = _git_status()
    except ContextError as exc:
        context["git_error"] = str(exc)

    context["tests"] = _test_summary()

    return context


def _serialize_ast(tree: Any) -> Dict[str, Any]:
    if hasattr(tree, "__dict__"):
        data = {k: _serialize_ast(v) for k, v in tree.__dict__.items()}
        data["__class__"] = tree.__class__.__name__
        return data
    if isinstance(tree, list):
        return [_serialize_ast(v) for v in tree]
    return tree


def _git_status() -> Dict[str, Any]:
    repo = Path.cwd()
    if not (repo / ".git").exists():
        raise ContextError("Not a git repository")

    def run(cmd: list[str]) -> str:
        return subprocess.check_output(cmd, text=True).strip()

    return {
        "branch": run(["git", "rev-parse", "--abbrev-ref", "HEAD"]),
        "status": run(["git", "status", "-sb"]),
        "diff": run(["git", "diff"]),
        "recent_commits": run(["git", "log", "-5", "--oneline"]),
    }


def _test_summary() -> Dict[str, Any]:
    coverage = Path("coverage.xml")
    if coverage.exists():
        return {"coverage_xml": str(coverage)}
    return {}
