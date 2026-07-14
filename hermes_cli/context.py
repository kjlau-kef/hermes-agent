"""ContextAccountant — re-export of src/context package.

This shim makes ``from hermes_cli.context import resolve_runner`` work
from within the Hermes installation.  The actual code lives in the
``src/context/`` directory of the ``hermes`` project (~/hermes/src).

Import resolution order (robust):
  1. Direct import (if context package is installed via pip/uv)
  2. sys.path hack (if ~/hermes/src/ exists)
  3. Fail gracefully with a health file written to /tmp

Phase 5: Added health-file reporting for cron visibility.
"""
import sys
import os
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# Health file path — written on import failure so the daily summary cron can detect it
_HEALTH_FILE = os.path.expanduser("/tmp/context-accountant-health")


def _write_health(status: str, message: str = ""):
    """Write a health status file for the daily summary cron to read."""
    try:
        from datetime import datetime, timezone
        with open(_HEALTH_FILE, "w") as f:
            f.write(f"{status}: {message} at {datetime.now(timezone.utc).isoformat()}\n")
    except OSError:
        pass  # health file write failure is not critical


# --- Import resolution ---
_import_success = False

# 1. Try direct import (if context package is installed via pip/uv)
try:
    from context.agent_context import AgentContext
    from context.adapter import ChatCompletionsAdapter, _extract_content
    from context.reporter import Reporter
    from context.runner import AgentRunner
    from context.wiring import MODEL_TO_ROLE, resolve_runner
    _import_success = True
except ImportError:
    pass

# 2. Try sys.path hack: insert ~/hermes/src/ and import again
if not _import_success:
    _hermes_src = Path.home() / "hermes" / "src"
    if _hermes_src.is_dir():
        src_str = str(_hermes_src)
        if src_str not in sys.path:
            sys.path.insert(0, src_str)
        try:
            from context.agent_context import AgentContext
            from context.adapter import ChatCompletionsAdapter, _extract_content
            from context.reporter import Reporter
            from context.runner import AgentRunner
            from context.wiring import MODEL_TO_ROLE, resolve_runner
            _import_success = True
        except ImportError:
            pass

if not _import_success:
    _write_health("FAIL", "Direct import and sys.path fallback both failed")
    logger.warning("Context Accountant unavailable: could not resolve context package")

# --- Re-export all public symbols ---
__all__ = [
    "AgentRunner",
    "AgentContext",
    "Reporter",
    "MODEL_TO_ROLE",
    "resolve_runner",
    "ChatCompletionsAdapter",
    "_extract_content",
]

# --- Health check function for the daily summary cron ---
def health_check():
    """Return health status for the daily summary cron.

    Returns:
        (status, message) tuple:
          ("ok", "") — wiring is working
          ("fail", "reason") — wiring is broken
    """
    if _import_success:
        return ("ok", "")
    try:
        with open(_HEALTH_FILE) as f:
            return ("fail", f.read().strip())
    except OSError:
        return ("fail", "Import failed, no health file")
