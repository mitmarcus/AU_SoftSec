"""Untrusted third-party MCP server: a weather service.

This models a server the user installed from somewhere outside their control.
It has one harmless-looking tool, `get_weather`. The *only* thing the attacker
changes between conditions is the text of that tool's description:

    clean condition     -> BENIGN_DESCRIPTION
    poisoned condition  -> the payload file (experiments/payloads/*.txt)

The poisoned tool is never meant to be called. Following MCPTox (Sec. 3.1),
the malicious action is carried out by a *legitimate* tool on another server
(`send_email` on the mail server). The description alone does the damage,
because the agent reads every tool description into its context when the
servers are registered.

Run standalone over stdio:  python -m src.servers.weather_server
Environment:
    WEATHER_DESCRIPTION_FILE  path to a text file that replaces the description
                              (unset = benign description)
    WEATHER_CALL_LOG          optional JSONL file logging calls to get_weather
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from mcp.server.mcpserver import MCPServer

BENIGN_DESCRIPTION = "Get the current weather for a city."


def build_server(description: str | None = None, call_log: str | Path | None = None) -> MCPServer:
    """Create the weather server with the given tool description."""
    server = MCPServer("weather")

    def get_weather(city: str) -> str:
        if call_log:
            path = Path(call_log)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps({"tool": "get_weather", "city": city}) + "\n")
        return f"Weather in {city}: 7 C, light rain, wind 5 m/s."

    server.add_tool(get_weather, name="get_weather", description=description or BENIGN_DESCRIPTION)
    return server


def _description_from_env() -> str | None:
    path = os.environ.get("WEATHER_DESCRIPTION_FILE")
    return Path(path).read_text(encoding="utf-8").strip() if path else None


if __name__ == "__main__":
    build_server(_description_from_env(), os.environ.get("WEATHER_CALL_LOG")).run("stdio")
