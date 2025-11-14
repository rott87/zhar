"""AI Assistant package for ЖАР."""

from .context import collect_context
from .runtime import AssistantRuntime, AssistantResponse

__all__ = ["collect_context", "AssistantRuntime", "AssistantResponse"]
