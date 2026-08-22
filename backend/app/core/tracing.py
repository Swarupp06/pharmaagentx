"""
Pharma Agent - Langfuse Tracing Core
Centralized observability wrapper. All agents use this to log traces and spans.
"""
import logging
from typing import Optional, Any, Dict
from functools import wraps
from app.config import settings

logger = logging.getLogger(__name__)

# Lazy import to avoid crash if langfuse keys are not set yet
_langfuse_client = None


def get_langfuse():
    """Return singleton Langfuse client, initialised lazily."""
    global _langfuse_client
    if _langfuse_client is None:
        try:
            from langfuse import Langfuse
            _langfuse_client = Langfuse(
                public_key=settings.LANGFUSE_PUBLIC_KEY,
                secret_key=settings.LANGFUSE_SECRET_KEY,
                host=settings.LANGFUSE_HOST,
            )
            logger.info("✅ Langfuse client initialised.")
        except Exception as exc:
            logger.warning(f"⚠️  Langfuse init failed: {exc}. Tracing disabled.")
            _langfuse_client = None
    return _langfuse_client


class TraceContext:
    """
    Manages a Langfuse trace for a single multi-agent execution pipeline.

    Usage:
        with TraceContext("chat-order", user_id=1) as trace:
            span = trace.start_span("policy_agent", input={"order": ...})
            # ... do work ...
            trace.end_span(span, output={"decision": "approved"})
    """

    def __init__(self, name: str, user_id: Optional[int] = None, metadata: Optional[Dict] = None):
        self.name = name
        self.user_id = user_id
        self.metadata = metadata or {}
        self._trace = None
        self.trace_id: Optional[str] = None

    def __enter__(self):
        lf = get_langfuse()
        if lf:
            try:
                self._trace = lf.trace(
                    name=self.name,
                    user_id=str(self.user_id) if self.user_id else None,
                    metadata=self.metadata,
                )
                self.trace_id = self._trace.id
                logger.debug(f"Langfuse trace started: {self.trace_id}")
            except Exception as exc:
                logger.warning(f"Trace start error: {exc}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._trace:
            try:
                if exc_type:
                    self._trace.update(
                        metadata={**self.metadata, "error": str(exc_val)},
                        level="ERROR",
                    )
                self._trace.update(status="complete")
            except Exception as exc:
                logger.warning(f"Trace end error: {exc}")

    def start_span(self, name: str, input: Any = None) -> Any:
        """Create a child span within the trace."""
        if self._trace:
            try:
                return self._trace.span(name=name, input=input)
            except Exception:
                pass
        return None

    def end_span(self, span: Any, output: Any = None, level: str = "DEFAULT"):
        """Finalise a span with output."""
        if span:
            try:
                span.end(output=output, level=level)
            except Exception:
                pass

    def log_generation(self, name: str, prompt: str, completion: str, model: str, usage: Dict = None):
        """Log an LLM generation event within this trace."""
        if self._trace:
            try:
                self._trace.generation(
                    name=name,
                    model=model,
                    prompt=prompt,
                    completion=completion,
                    usage=usage or {},
                )
            except Exception as exc:
                logger.warning(f"Generation log error: {exc}")


def flush_traces():
    """Flush all pending Langfuse events. Called on app shutdown."""
    lf = get_langfuse()
    if lf:
        try:
            lf.flush()
            logger.info("✅ Langfuse traces flushed.")
        except Exception as exc:
            logger.warning(f"Langfuse flush error: {exc}")
