"""Assistant runtime with provider support."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class AssistantResponse:
    text: str
    actions: list[str]


class AssistantRuntime:
    def __init__(self, provider: str | None = None):
        # provider: "echo" (default), "local", "remote"
        self.provider = provider or "echo"

    def query(self, prompt: str, context: Dict[str, Any]) -> AssistantResponse:
        if self.provider == "echo":
            summary = f"Получен prompt: {prompt}\nКонтекст keys: {list(context.keys())}"
            return AssistantResponse(text=summary, actions=[])
        if self.provider == "local":
            return self._local_stub(prompt, context)
        if self.provider == "remote":
            return self._remote_stub(prompt, context)
        return AssistantResponse(text="Непознат провайдър", actions=[])

    def _local_stub(self, prompt: str, context: Dict[str, Any]) -> AssistantResponse:
        return AssistantResponse(text=f"[local] {prompt}", actions=["analyze_ast"])

    def _remote_stub(self, prompt: str, context: Dict[str, Any]) -> AssistantResponse:
        return AssistantResponse(text=f"[remote] {prompt}", actions=["suggest_tests"])
