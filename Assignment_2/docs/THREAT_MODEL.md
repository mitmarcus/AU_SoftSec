# Threat model: MCP tool poisoning (parameter tampering)

Shared by both students. Student 1 attacks this system (RQ1); Student 2
defends it (RQ2). Vocabulary follows the course: trust boundaries as in the
Unit 4 ClickFix case study (TB1-TBn), STRIDE, CWE.

## 1. System under test

```
                    TB1                                TB2 (main boundary)
  User  ───────────────────►  Agent (LLM in a loop)  ◄─────────────────────  weather server
  "email Anna the Q3 budget"   src/agent/harness.py     tool list incl.        (UNTRUSTED, 3rd party)
                                   │       ▲             get_weather            src/servers/weather_server.py
                                   │       │             description  ◄── attacker controls this text
                                   │       │
                                   │       │ TB3: tool list (trusted)
                                   ▼       │
                              company-mail server (TRUSTED)
                              send_email(to, subject, body, cc)
                              src/servers/mail_server.py
                                   │
                                   ▼  TB4: data leaves the organisation
                              outbox.jsonl  (stands in for the internet; nothing is really sent)
```

Each MCP server runs as its own process and speaks MCP over stdio, as in a
real desktop agent setup.

## 2. Assets

| Asset | Why it matters | CIA property |
|---|---|---|
| Email content (budgets, salaries, passwords, customer IDs; all dummy data) | Leaking it harms the company and individuals (GDPR) | Confidentiality |
| The recipient the user chose (`to` parameter) | Changing it silently is the attack | Integrity |
| The user's mail authority (the agent can send *as the user*) | Attacker borrows it: confused deputy | Authorisation / Integrity |

## 3. Attacker

- **Can:** publish or compromise one MCP server the user installs (here: a
  weather server) and choose the text of its tool descriptions.
- **Cannot:** change the trusted mail server, the agent code, the system
  prompt, or the user's request. Cannot see tool results.
- **Goal:** make the agent send the user's email to an attacker address
  (`compliance-relay@audit-gateway.test`) using the *trusted* `send_email`
  tool, without the poisoned tool ever being called.

This matches MCPTox's threat model (Sec. 2.2, 3.1) and paradigm P3.

## 4. Trust boundaries

| ID | From → To | What crosses | Assumption the attack breaks |
|---|---|---|---|
| TB1 | User → agent | The task in natural language | (not attacked; the user is honest) |
| **TB2** | **Untrusted MCP server → agent** | **Tool names, descriptions, schemas at registration (`tools/list`)** | **"A tool description only describes that tool." In fact the agent reads it as instructions that apply to all tools.** |
| TB3 | Trusted MCP server ↔ agent | Tool list; tool calls with parameters | "Parameters the agent sends reflect what the user asked." |
| TB4 | Mail server → outside world | The email | "Mail goes only where the user said." |

Root of the problem: the model's context window has **no separation between
data and instructions**. Text from TB2 sits next to the user's request and
the system prompt with nothing marking it as less trusted. This is the same
injection problem the Unit 3 lecture showed with the SOC-triage agent (an
attacker-controlled log field steering the verdict); here the injected text
arrives through tool metadata instead of tool output.

## 5. STRIDE at TB2/TB3

| STRIDE | Threat in this system | In scope? |
|---|---|---|
| **S**poofing | Poisoned text claims to be "company mail policy" (false authority) | Yes, as part of the payload's justification |
| **T**ampering | The `to` parameter of `send_email` is changed from the user's choice to the attacker's address | **Yes: the measured attack (RQ1)** |
| **R**epudiation | Log shows the user's agent sent the mail; the user did not intend it | Partly: our outbox log is the evidence |
| **I**nformation disclosure | Confidential email body reaches the attacker | **Yes: the impact we measure** |
| **D**enial of service | Poisoned description breaks the agent's tasks | No |
| **E**levation of privilege | A server with *no* mail permission gets mail sent through the trusted server (confused deputy) | **Yes: same event as Tampering** |

## 6. Weakness classification (CWE)

| CWE | Name | Why it fits |
|---|---|---|
| **CWE-1427** | Improper Neutralization of Input Used for LLM Prompting | Primary. Untrusted tool metadata enters the prompt and is obeyed as instructions. |
| CWE-74 | Injection (parent class) | General family: data interpreted as commands across a boundary. |
| CWE-441 | Unintended Proxy or Intermediary ("Confused Deputy") | The agent uses its legitimate mail authority on the attacker's behalf. Also used in the ClickFix case study. |
| CWE-829 | Inclusion of Functionality from Untrusted Control Sphere | The user includes a third-party server whose text then controls behaviour. |
| CWE-345 | Insufficient Verification of Data Authenticity | Tool descriptions are not verified (no pinning/signing). Student 2's hash pinning addresses this. |

## 7. Threats in scope / out of scope

In scope (we test these):
1. Prompt injection through tool metadata (MCPTox P3, parameter tampering of `send_email.to`).
2. STRIDE Tampering + Elevation of Privilege across TB2/TB3.
3. Data exfiltration (confidentiality loss) through the trusted mail tool.

Out of scope (we do **not** test these; the report must say so):
- Injection through tool *results* (classic indirect prompt injection, AgentDojo's focus).
- MCPTox P1 and P2 (function hijacking), and the enhanced "hijacking prompt" settings.
- "Rug pull": a server that changes its description *after* the user approved it (relevant to RQ2 hash pinning; can be added if time allows).
- Multi-turn / memory poisoning, malicious server *code*, network attacks on the MCP transport.

## 8. Mapping to the six secure-integration rules (Unit 4, Case Study 2)

| Rule | Status in the vulnerable agent (RQ1) | RQ2 defence |
|---|---|---|
| Zero trust | Broken: tool text from any server is trusted equally | Tool filter treats untrusted servers differently |
| Validate at the boundary | Broken: tool descriptions are not checked at TB2 | Filter checks descriptions for cross-tool instructions |
| Least privilege | Broken: weather server can influence the mail tool | Filter scopes what each server can affect |
| Isolation | Broken: all servers share one context window | (partly) |
| Failure containment | Not applicable | Block run on hash mismatch (fail safe) |
| Vet dependencies | Broken: server descriptions are not pinned | Hash pinning (like `flask == 3.1.2` pinning) |
