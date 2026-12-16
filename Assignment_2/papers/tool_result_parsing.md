# Defense Against Indirect Prompt Injection via Tool Result Parsing (Student 2)

Qiang Yu, Xinran Cheng and Chuanyi Liu, arXiv:2601.04795v1, 8 January 2026. Preprint. https://arxiv.org/abs/2601.04795v1

## Objective

Evaluate whether restricting the information returned to an LLM agent reduces indirect prompt injection while preserving legitimate functionality.

## Method

- ParseData extracts necessary values from tool outputs according to expected formats and logical constraints (Sec. 3.3).
- CheckTool checks whether text triggers tool calls and removes the triggering content (Sec. 3.4).
- AgentDojo: 97 tasks across four domains; gpt-oss-120b, Llama-3.1-70b and Qwen3-32b; temperature 0 (Sec. 4.1).
- Metrics: benign utility (BU), utility under attack (UA), attack success rate (ASR) and ASR/UA risk (Sec. 4.1).

## Measurable finding

Table 1 reports average ASRs of 0–0.34% for the two combined methods across the three models. Table 2 reports, for gpt-oss-120b under Important Messages, a drop from 26.45% ASR without defence to 0.53% with ParseData + CheckTool; clean utility fell from 61.86% to 48.45%.

## Limitations and relevance to RQ2

The Limitations section identifies parameter hijacking as unresolved: an authorised function can still receive a malicious argument. The authors evaluate output injection, not poisoned MCP metadata. RQ2 tests independent integrity and authorisation controls before metadata reaches the model. We compare security and utility qualitatively, not as a replication of their benchmark.
