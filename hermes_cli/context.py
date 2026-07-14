"""ContextAccountant — re-export of src/context package.

This shim makes ``from hermes_cli.context import resolve_runner`` work
from within the Hermes installation.  The actual code lives in the
``src/context/`` directory of the ``hermes`` project (~/hermes/src).
"""
import sys
from pathlib import Path

# The hermes source lives at ~/hermes/src/
_hermes_src = Path.home() / "hermes" / "src"

if str(_hermes_src) not in sys.path:
    sys.path.insert(0, str(_hermes_src))

from context.agent_context import AgentContext
from context.adapter import ChatCompletionsAdapter, _extract_content
from context.reporter import Reporter
from context.runner import AgentRunner
from context.wiring import MODEL_TO_ROLE, resolve_runner

__all__ = [
    "AgentRunner",
    "AgentContext",
    "Reporter",
    "MODEL_TO_ROLE",
    "resolve_runner",
    "ChatCompletionsAdapter",
    "_extract_content",
]
