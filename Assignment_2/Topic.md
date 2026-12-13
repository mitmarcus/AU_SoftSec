## Topic and research proposal

**Topic:** MCP Tool poisoning in agents

**Relevant papers we found:**
- [MCPTox](https://arxiv.org/abs/2508.14925v1)
- [AgentDojo](https://arxiv.org/abs/2406.13352)
- [Defense via Tool Result Parsing](https://arxiv.org/abs/2601.04795v1)

**Possible research questions:**
1. Does parameter-tampering poisoning succeed against our agent at a rate near the 46.7% MCPTox reports, over 50 runs per model?
2. Do pinned tool-description hashes plus a tool filter lower that rate, and how many benign tasks fail as a result?

**Possible threats in scope:**

- Prompt injection through tool metadata,
- STRIDE tampering and elevation of privilege across the server-to-agent trust boundary,
- Data exfiltration breaking confidentiality.

