from fastapi.testclient import TestClient
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from agent import build_agent
from main import app, get_agent
from order_tools import get_order, get_return_policy


class ScriptedModel(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


def call(name, args, call_id):
    return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": call_id}])


def test_return_question_through_api():
    steps = [
        call("get_order", {"order_id": "1042"}, "order"),
        call("get_return_policy", {"category": "home"}, "policy"),
        AIMessage(content="Yes. Five days is within the 14-day return window."),
    ]
    agent = build_agent(ScriptedModel(messages=iter(steps)))
    app.dependency_overrides[get_agent] = lambda: agent
    try:
        with TestClient(app) as client:
            response = client.post("/ask", json={"question": "Can I return order 1042?"})
            assert response.status_code == 200
            assert response.json() == {
                "answer": steps[-1].content,
                "tools_used": ["get_order", "get_return_policy"],
            }
            assert client.post("/ask", json={"question": "  "}).status_code == 422
    finally:
        app.dependency_overrides.pop(get_agent)


def test_sample_data():
    assert get_order.invoke({"order_id": "#1042"})["days_since_delivery"] == 5
    assert get_order.invoke({"order_id": "9999"})["found"] is False
    assert get_return_policy.invoke({"category": "Home"})["window_days_after_delivery"] == 14
