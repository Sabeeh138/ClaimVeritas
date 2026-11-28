"""Explicit offline provider selection; no network sender or automatic fallback."""

from app.core.budget import BudgetDenied
from app.core.groq import GroqClient


def build_model(settings, *, mode="mock", transport=None, scenario="insufficient"):
    if settings.live_llm_enabled:
        raise BudgetDenied("G8-B1 application selection is offline only")
    if mode == "mock":
        from app.workflow.mock import OfflineWorkflowModel

        return OfflineWorkflowModel(scenario)
    if mode == "groq-offline" and settings.llm_provider == "groq" and transport is not None:
        return GroqClient(settings, transport=transport, offline=True)
    raise BudgetDenied("Unsupported mode/provider; no automatic fallback")
