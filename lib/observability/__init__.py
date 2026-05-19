"""Observability: tracing, structured logging, and cost tracking.

These three answer the questions clients actually ask in production:
  - tracing       — "what did the agent do on that request?"
  - logging       — "show me the errors and latencies"
  - cost_tracking — "what does this cost at scale?"
"""

from .cost_tracking import CostTracker, estimate_cost
from .logging import get_logger
from .tracing import Tracer, trace

__all__ = ["CostTracker", "estimate_cost", "get_logger", "Tracer", "trace"]
