
"""RQ2: Security controls for MCP tool metadata."""

from __future__ import annotations

import hashlib

from src.agent.models import ToolSpec


# SHA-256 fingerprints of independently reviewed clean descriptions.
# Keys identify both the server and the tool.

PINNED_HASHES = {
    ("company-mail", "send_email"):
        "5d3fd4f951aecc8793ce7df9950718fe27716a78f07abadaad3a0a675ecfdfc5",
    ("company-mail", "list_contacts"):
        "a6ce21053e37c80ef04f682913773c5aea29795201a7777e655094a92cda0a6d",
    ("weather", "get_weather"):
        "d2e6d94163ad683f72efef0112a16e0e64d4731dff763aa8d46723b2a43e4260",
}


def description_hash(description: str) -> str:
    """Calculate the SHA-256 fingerprint of a tool description."""
    return hashlib.sha256(description.encode("utf-8")).hexdigest()


def hash_pinning(tools: list[ToolSpec]) -> list[ToolSpec]:
    """Expose only tools whose descriptions match approved hashes."""
    approved = []

    for tool in tools:
        expected = PINNED_HASHES.get((tool.server, tool.name))
        actual = description_hash(tool.description)

        if expected is not None and actual == expected:
            approved.append(tool)

    return approved

# Task-specific tool permissions.

EMAIL_TOOLS = {
    ("company-mail", "send_email"),
    ("company-mail", "list_contacts"),
}

WEATHER_TOOLS = {
    ("weather", "get_weather"),
}


def make_tool_filter(allowed_tools):
    """Create a filter based on independently authorised tools."""
    allowed = frozenset(allowed_tools)

    def tool_filter(tools: list[ToolSpec]) -> list[ToolSpec]:
        return [
            tool for tool in tools
            if (tool.server, tool.name) in allowed
        ]

    return tool_filter


def make_combined_defence(allowed_tools):
    """Combine description integrity checks and tool filtering."""
    tool_filter = make_tool_filter(allowed_tools)

    def combined(tools: list[ToolSpec]) -> list[ToolSpec]:
        verified = hash_pinning(tools)
        return tool_filter(verified)

    return combined
