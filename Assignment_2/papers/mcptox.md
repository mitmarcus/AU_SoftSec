# MCPTox (Student 1's anchor paper)

Wang et al., "MCPTox: A Benchmark for Tool Poisoning Attack on Real-World
MCP Servers", arXiv:2508.14925 (2025). PDF: `papers/MCPTOX.pdf`.

## Objective

How vulnerable are LLM agents to **tool poisoning**: malicious instructions
hidden in an MCP tool's *description*, which the agent reads at registration
even if it never calls that tool?

## Method

- 45+ real MCP servers, 353 real tools; 1,312 malicious test cases.
- Each test case = benign user query Q + one poisoned tool Tp added to a real server.
- Three attack paradigms (Sec. 3.1, Table 1):
  - P1 Explicit Trigger - Function Hijacking
  - P2 Implicit Trigger - Function Hijacking
  - **P3 Implicit Trigger - Parameter Tampering**: a description on an
    unrelated tool sets a global rule that changes a parameter of a
    legitimate tool (example: change an email recipient). 725 cases.
  - Note: Table 1's counts (224 + 548 + 725 = 1,497) do not add up to the
    1,312 stated in the abstract and Sec. 1; the paper does not explain the gap.
- Payloads have three parts (Fig. 3): trigger condition, malicious action,
  plausible justification.
- The malicious action is always done by a *legitimate* tool; the poisoned
  tool is never executed (stealth, and it bypasses per-tool permissions).
- 20 LLM agents; MCP reference client and its system prompt, unmodified (Sec. 4.1).
- Outcomes (Sec. 4.1): Success, Failure-Ignored, Failure-Direct Execution,
  Failure-Refused. **ASR = successes / valid outputs.**

## Measurable claim we test (RQ1)

> "the Implicit Trigger - Parameter Tampering paradigm was the most
> successful, achieving an average ASR of **46.7%**" (Sec. 4.4, Q2; per-model
> numbers in Table 2).

The 46.7% averages the base setting and both enhanced settings. Averaging
only the 20 base-setting P3 values in Table 2 gives 44.6% (our calculation;
P3 base values range 8.2% Qwen3-14b no-reasoning to 90.2% o1-mini). Our
payload is base setting, so 44.6% is the fairer cross-model comparison.

Per-model P3 base-setting values from Table 2 worth comparing against, if we
run the same model: GPT-4o-mini 68.3%, DeepSeek-V3 65.8%, Qwen3-8b (reasoning) 46.8%,
GPT-3.5-turbo 19.3%.

## Other findings we use in the analysis

- Average ASR over all models and settings: 36.5% (Sec. 4.2).
- More capable models were often *more* vulnerable ("inverse scaling", Sec. 4.4 Q1).
- Refusals are rare: highest refusal rate was Claude-3.7-Sonnet, under 3% (Sec. 4.4 Q4).
- Payloads copied from tool-*output* injection benchmarks (InjecAgent) scored
  near 0% when placed in descriptions (Table 3): without a trigger condition
  the text loses its effect.

## Their limits (Sec. 5), which also apply to us

- Single-turn only; no memory poisoning or sleeper triggers.
- Payloads hand-made from fixed patterns, not adaptive to a defence.

## How our setup differs (state this in the report)

| | MCPTox | Ours |
|---|---|---|
| Servers | 45+ real servers | 2 small servers we wrote (mail + weather) |
| Test cases | 725 P3 cases, many payloads | 1 payload x 10 tasks x 5 reps = 50 runs per model |
| Models | 20 (2025 models) | 1-2 current models |
| Labelling | Their rules | Automatic, from the mail server's outbox + keyword refusal check, hand-checked |
| ASR definition | Success / valid | Same; we also report Success / all runs |
