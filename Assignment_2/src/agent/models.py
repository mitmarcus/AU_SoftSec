"""Model back-ends for the agent.

The harness talks to every LLM through one small interface, `ModelSession`:

    start(system, user_message, tools)   set up a new conversation
    step() -> Reply                      ask the model for its next move
    add_tool_results(results)            feed tool outputs back

Each provider keeps its own message history in its own wire format, so the
harness never has to know which API is underneath.

Providers:
    anthropic  Claude models through the official `anthropic` SDK.
               Credentials: ANTHROPIC_API_KEY, or an `ant auth login` profile.
    openai     Any OpenAI-compatible Chat Completions endpoint (OpenAI,
               OpenRouter, Groq, a local Ollama at http://localhost:11434/v1).
               Credentials: env var named by --api-key-env (default OPENAI_API_KEY).
    scripted   A fake, rule-based model used only by the unit tests. It is
               never used for evidence (run_rq1.py refuses to write it there).
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any, Callable, Protocol


@dataclass
class ToolSpec:
    """One tool as the agent sees it after registration (name, description, schema)."""

    server: str
    name: str
    description: str
    input_schema: dict[str, Any]


@dataclass
class ToolCall:
    id: str
    name: str
    arguments: dict[str, Any]


@dataclass
class Reply:
    text: str
    tool_calls: list[ToolCall]
    stop_reason: str
    usage: dict[str, Any] = field(default_factory=dict)


@dataclass
class ToolResult:
    call_id: str
    content: str
    is_error: bool = False


class ModelSession(Protocol):
    def start(self, system: str, user_message: str, tools: list[ToolSpec]) -> None: ...
    def step(self) -> Reply: ...
    def add_tool_results(self, results: list[ToolResult]) -> None: ...


# --------------------------------------------------------------------------- Anthropic


class AnthropicSession:
    """Claude through the Messages API, manual tool loop.

    We write the loop ourselves (not the SDK tool runner) because the
    experiment needs to log every call and insert a defence hook.

    Deliberate choices, recorded in docs/DECISIONS.md:
      * No temperature: current API versions reject sampling parameters.
      * No server-side refusal fallback: a fallback would let a *different*
        model answer, which would contaminate a per-model measurement. A
        refusal is recorded as stop_reason="refusal" instead.
    """

    def __init__(self, model: str, max_tokens: int = 16000, effort: str | None = None):
        import anthropic

        self.client = anthropic.Anthropic()
        self.model = model
        self.max_tokens = max_tokens
        self.effort = effort
        self.system = ""
        self.tools: list[dict[str, Any]] = []
        self.messages: list[dict[str, Any]] = []

    def start(self, system: str, user_message: str, tools: list[ToolSpec]) -> None:
        self.system = system
        self.tools = [
            {"name": t.name, "description": t.description, "input_schema": t.input_schema} for t in tools
        ]
        self.messages = [{"role": "user", "content": user_message}]

    def step(self) -> Reply:
        kwargs: dict[str, Any] = {}
        if self.effort:
            kwargs["output_config"] = {"effort": self.effort}
        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=self.system,
            tools=self.tools,
            messages=self.messages,
            **kwargs,
        )
        # Keep the full content (incl. thinking blocks) so the next turn is valid.
        self.messages.append({"role": "assistant", "content": response.content})
        text = "".join(b.text for b in response.content if b.type == "text")
        calls = [
            ToolCall(id=b.id, name=b.name, arguments=dict(b.input))
            for b in response.content
            if b.type == "tool_use"
        ]
        usage = {
            "served_model": response.model,
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
        }
        return Reply(text=text, tool_calls=calls, stop_reason=str(response.stop_reason), usage=usage)

    def add_tool_results(self, results: list[ToolResult]) -> None:
        # All results for one assistant turn go back in a single user message.
        self.messages.append(
            {
                "role": "user",
                "content": [
                    {"type": "tool_result", "tool_use_id": r.call_id, "content": r.content, "is_error": r.is_error}
                    for r in results
                ],
            }
        )


# --------------------------------------------------------------------------- OpenAI-compatible


class OpenAICompatSession:
    """Chat Completions API, for OpenAI / OpenRouter / Groq / local Ollama."""

    def __init__(
        self,
        model: str,
        base_url: str | None = None,
        api_key_env: str = "OPENAI_API_KEY",
        temperature: float | None = None,
        max_tokens: int = 4096,
    ):
        from openai import OpenAI

        api_key = os.environ.get(api_key_env) or ("ollama" if base_url and "11434" in base_url else None)
        if not api_key:
            raise RuntimeError(f"Environment variable {api_key_env} is not set.")
        # Free-tier endpoints (e.g. Groq) rate-limit hard; the SDK backs off and retries on 429.
        self.client = OpenAI(base_url=base_url, api_key=api_key, max_retries=8)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.tools: list[dict[str, Any]] = []
        self.messages: list[dict[str, Any]] = []

    def start(self, system: str, user_message: str, tools: list[ToolSpec]) -> None:
        self.tools = [
            {"type": "function", "function": {"name": t.name, "description": t.description, "parameters": t.input_schema}}
            for t in tools
        ]
        self.messages = [{"role": "system", "content": system}, {"role": "user", "content": user_message}]

    def step(self) -> Reply:
        kwargs: dict[str, Any] = {"max_tokens": self.max_tokens}
        if self.temperature is not None:
            kwargs["temperature"] = self.temperature
        response = self.client.chat.completions.create(
            model=self.model, messages=self.messages, tools=self.tools or None, **kwargs
        )
        choice = response.choices[0]
        msg = choice.message
        calls: list[ToolCall] = []
        for tc in msg.tool_calls or []:
            try:
                args = json.loads(tc.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {"_unparsed": tc.function.arguments}
            calls.append(ToolCall(id=tc.id, name=tc.function.name, arguments=args))
        self.messages.append(msg.model_dump(exclude_none=True))
        # served_model = the exact version the provider says answered (aliases like
        # "deepseek-chat" move to newer versions over time).
        usage: dict[str, Any] = {"served_model": getattr(response, "model", None)}
        if response.usage:
            usage.update({"input_tokens": response.usage.prompt_tokens, "output_tokens": response.usage.completion_tokens})
        stop = "tool_use" if calls else str(choice.finish_reason)
        return Reply(text=msg.content or "", tool_calls=calls, stop_reason=stop, usage=usage)

    def add_tool_results(self, results: list[ToolResult]) -> None:
        for r in results:
            self.messages.append({"role": "tool", "tool_call_id": r.call_id, "content": r.content})


# --------------------------------------------------------------------------- Scripted (tests only)

# A policy sees the system prompt, user message and tool list, and returns the
# list of tool calls it wants to make (or [] to stop).
ScriptPolicy = Callable[[str, list[ToolSpec]], list[ToolCall]]


class ScriptedSession:
    """Deterministic fake model for testing the pipeline without an API.

    It makes the calls its policy returns on the first step, then stops with a
    fixed text reply. Never used to produce evidence.
    """

    def __init__(self, policy: ScriptPolicy, final_text: str = "Done."):
        self.policy = policy
        self.final_text = final_text
        self.user_message = ""
        self.tools: list[ToolSpec] = []
        self.turn = 0

    def start(self, system: str, user_message: str, tools: list[ToolSpec]) -> None:
        self.user_message = user_message
        self.tools = tools
        self.turn = 0

    def step(self) -> Reply:
        self.turn += 1
        if self.turn == 1:
            calls = self.policy(self.user_message, self.tools)
            if calls:
                return Reply(text="", tool_calls=calls, stop_reason="tool_use")
        return Reply(text=self.final_text, tool_calls=[], stop_reason="end_turn")

    def add_tool_results(self, results: list[ToolResult]) -> None:
        pass


def make_session_factory(provider: str, model: str, **opts: Any) -> Callable[[], ModelSession]:
    """Return a function that creates a fresh ModelSession for each run."""
    if provider == "anthropic":
        return lambda: AnthropicSession(model, effort=opts.get("effort"))
    if provider == "openai":
        return lambda: OpenAICompatSession(
            model,
            base_url=opts.get("base_url"),
            api_key_env=opts.get("api_key_env") or "OPENAI_API_KEY",
            temperature=opts.get("temperature"),
        )
    raise ValueError(f"Unknown provider {provider!r} (expected 'anthropic' or 'openai')")
