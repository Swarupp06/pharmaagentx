from typing import Any
import pytest
from app.services.langfuse_service import TraceContext
from app.schemas.chat_schema import ChatMessageResponse
from app.routes.chat_routes import handle_chat
from app.schemas.chat_schema import ChatMessageRequest
from app.agents.base_agent import AgentContext

class MockTrace:
    def __init__(self, trace_id, url):
        self.id = trace_id
        self._url = url

    def get_trace_url(self):
        return self._url

def test_trace_context_stores_id_and_url():
    mock_trace = MockTrace("trace-123", "http://langfuse/trace-123")
    ctx = TraceContext(trace_id=mock_trace.id, trace_obj=mock_trace)
    
    assert ctx.trace_id == "trace-123"
    assert ctx.trace_url == "http://langfuse/trace-123"

def test_chat_message_response_accepts_url():
    # Verify the schema accepts trace_url
    resp = ChatMessageResponse(
        status="approved",
        message="Done",
        order_id=5,
        trace_id="t-1",
        trace_url="http://url"
    )
    assert resp.trace_url == "http://url"
    
    # Verify it remains valid with trace_url=None
    resp2 = ChatMessageResponse(
        status="approved",
        message="Done",
        order_id=5,
        trace_id=None,
        trace_url=None
    )
    assert resp2.trace_url is None

def test_chat_route_returns_trace_url(monkeypatch):
    class FakeOrchestrator:
        def __init__(self, db):
            pass
        def process_message(self, user_id, session_id, raw_message):
            fake_ctx = AgentContext(user_id=1, session_id="sid", raw_message="test")
            fake_ctx.intent = "order"
            fake_ctx.final_reply = "Order ok"
            fake_ctx.order_id = 99
            mock_trace = MockTrace("real-trace", "http://real-url")
            fake_ctx.trace_context = TraceContext("real-trace", mock_trace)
            return fake_ctx

    monkeypatch.setattr("app.routes.chat_routes.Orchestrator", FakeOrchestrator)
    
    class FakeDB:
        def add(self, *args): pass
        def commit(self): pass
    
    class FakeUser:
        id = 1
        
    req = ChatMessageRequest(message="Hello")
    
    res = handle_chat(payload=req, db=FakeDB(), current_user=FakeUser())
    
    assert res["trace_id"] == "real-trace"
    assert res["trace_url"] == "http://real-url"
    assert res["message"] == "Order ok"

def test_chat_route_handles_missing_tracing(monkeypatch):
    class FakeOrchestrator:
        def __init__(self, db):
            pass
        def process_message(self, user_id, session_id, raw_message):
            fake_ctx = AgentContext(user_id=1, session_id="sid", raw_message="test")
            fake_ctx.intent = "order"
            fake_ctx.final_reply = "Order ok"
            fake_ctx.trace_context = None # Tracing unavailable/disabled
            return fake_ctx

    monkeypatch.setattr("app.routes.chat_routes.Orchestrator", FakeOrchestrator)
    
    class FakeDB:
        def add(self, *args): pass
        def commit(self): pass
    
    class FakeUser:
        id = 1
        
    req = ChatMessageRequest(message="Hello")
    
    res = handle_chat(payload=req, db=FakeDB(), current_user=FakeUser())
    
    assert res["trace_id"] is None
    assert res["trace_url"] is None
    assert res["message"] == "Order ok"
