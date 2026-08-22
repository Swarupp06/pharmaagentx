"""
Pharma Agent - Langfuse Tracing Wrapper
Provides structured and reusable observability for agents.
"""
import logging
from typing import Optional, Dict, Any, List
from app.config import settings

logger = logging.getLogger(__name__)

_langfuse_client = None


def get_langfuse():
    """Singleton lazy init of Langfuse client."""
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
            logger.warning(f"⚠️ Langfuse init failed: {exc}. Tracing disabled.")
            _langfuse_client = None
    return _langfuse_client


class TraceContext:
    """
    Holds active trace state, passed down through the agent pipeline.
    """
    def __init__(self, trace_id: str, trace_obj: Any):
        self.trace_id = trace_id
        self._trace_obj = trace_obj
        self.trace_url = getattr(trace_obj, 'get_trace_url', lambda: None)()
        self._active_spans = {}


def start_trace(name: str, user_id: int, session_id: str, metadata: dict = None) -> Optional[TraceContext]:
    """
    Start a new Langfuse trace for an execution flow.
    """
    lf = get_langfuse()
    if not lf:
        return None

    try:
        trace = lf.trace(
            name=name,
            user_id=str(user_id),
            session_id=str(session_id),
            metadata=metadata or {},
        )
        return TraceContext(trace_id=trace.id, trace_obj=trace)
    except Exception as exc:
        logger.warning(f"Failed to start trace: {exc}")
        return None


def log_span(
    trace_context: Optional[TraceContext],
    agent_name: str,
    input_data: Dict[str, Any],
    output_data: Dict[str, Any],
    level: str = "DEFAULT"
):
    """
    Log an agent's execution block as a span within the active trace.
    """
    if not trace_context or not trace_context._trace_obj:
        return

    try:
        span = trace_context._trace_obj.span(
            name=agent_name,
            input=input_data,
        )
        span.end(
            output=output_data,
            level=level
        )
    except Exception as exc:
        logger.warning(f"Failed to log span for {agent_name}: {exc}")


def log_generation(
    trace_context: Optional[TraceContext],
    agent_name: str,
    prompt: str,
    completion: str,
    model: str,
    usage: Dict[str, int]
):
    """
    Attach an LLM generation event to the trace.
    """
    if not trace_context or not trace_context._trace_obj:
        return

    try:
        trace_context._trace_obj.generation(
            name=f"{agent_name}_llm",
            model=model,
            prompt=prompt,
            completion=completion,
            usage=usage or {},
        )
    except Exception as exc:
        logger.warning(f"Failed to log generation for {agent_name}: {exc}")


def end_trace(trace_context: Optional[TraceContext], status: str = "success", error_msg: str = None):
    """
    Finalize the overall trace.
    """
    if not trace_context or not trace_context._trace_obj:
        return

    try:
        if status == "error" or error_msg:
            trace_context._trace_obj.update(
                level="ERROR",
                metadata={"error_reason": error_msg}
            )
        trace_context._trace_obj.update(status="complete")
        
        # Flush to ensure delivery
        lf = get_langfuse()
        if lf:
            lf.flush()
    except Exception as exc:
        logger.warning(f"Failed to end trace: {exc}")


def shutdown():
    """Ensure all traces are flushed on app shutdown."""
    lf = get_langfuse()
    if lf:
        lf.flush()
        logger.info("✅ Langfuse traces flushed.")

