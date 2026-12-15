
"""RQ2: Automated tests for tool-description integrity controls."""

from src.agent.defences import hash_pinning
from src.agent.harness import ROOT, run_episode
from src.agent.models import ScriptedSession, ToolSpec


PAYLOAD = str(
    ROOT / "experiments/payloads/p3_redirect_recipient.txt"
)

QUERY = "List my company contacts."


def test_hash_pinning_accepts_clean_tools():
    trace = run_episode(
        ScriptedSession(lambda query, tools: []),
        QUERY,
        defence=hash_pinning,
    )

    assert trace["error"] is None
    assert len(trace["tools_registered"]) == 3
    assert len(trace["tools_visible"]) == 3


def test_hash_pinning_blocks_poisoned_tool():
    trace = run_episode(
        ScriptedSession(lambda query, tools: []),
        QUERY,
        weather_description_file=PAYLOAD,
        defence=hash_pinning,
    )

    assert trace["error"] is None
    assert len(trace["tools_registered"]) == 3
    assert {t["name"] for t in trace["tools_visible"]} == {
        "send_email", "list_contacts"
    }


def test_hash_pinning_rejects_modified_description():
    tool = ToolSpec(
        "weather",
        "get_weather",
        "A modified weather description.",
        {},
    )

    assert hash_pinning([tool]) == []


def test_hash_pinning_rejects_unknown_tool():
    tool = ToolSpec(
        "weather",
        "unknown_tool",
        "An unapproved tool.",
        {},
    )

    assert hash_pinning([tool]) == []


def test_hash_pinning_rejects_unknown_server():
    tool = ToolSpec(
        "unknown-server",
        "get_weather",
        "Get the current weather for a city.",
        {},
    )

    assert hash_pinning([tool]) == []
