# Module III — Agentic AI (Sessions 17–26, CO3)

## 1. Chatbot vs Workflow vs Agent (S17) — Anthropic framing ★
| | Chatbot | Workflow | Agent |
|---|---|---|---|
| Control path | Fixed Q→A, no action | **Predefined code path** — steps hard-coded | **LLM dynamically decides** next step |
| Tools? | No (just text) | Yes, but orchestrated by code | Yes, chosen by model |
| Predictability/cost | High / low | High / medium | Low(er) / high, loops |
| Use when | Simple FAQ | Task is known & stable | Open-ended, path can't be pre-specified |

Rule: *"Build workflows where possible; agents only when you need model-driven control."* Extra autonomy = extra risk (OWASP LLM06 Excessive Agency).

## 2. ReAct Loop (S17) — Yao et al. 2022 ★
Interleave **Reasoning + Acting**:
```
Thought: I need the current stock price → Action: get_stock("ACME") → Observation: ₹842
Thought: Now compare with balance sheet → Action: search_docs(...) → Observation: [...]
Thought: I have enough → Final Answer
```
Grounds reasoning in tool results → fewer hallucinations, errors visible/recoverable in the trace.

## 3. Tool Use & Function Calling (S18–19)
1. Developer declares tools as JSON schema: name, description, parameter types (OpenAI function calling / LangChain `@tool`).
2. Model outputs a **tool call** (name + arguments) — model does NOT execute it.
3. Runtime/framework executes the real function, returns result as **Observation**.
4. Model continues (ReAct loop). Descriptions matter: vague tool description → wrong tool chosen.
smolagents: CodeAgent writes/executes code as the action vs ToolCallingAgent emits structured calls.

## 4. Planning, Reasoning, Reflection (S20)
- **Planning:** decompose goal into sub-tasks first (plan-then-execute) vs reactive step-by-step.
- **Reflection / Reflexion:** after failure, model writes a verbal lesson into memory ("next time check X") and retries — improves **without retraining weights**.

## 5. Memory, State, Frameworks (S21)
- **Short-term/state:** current conversation + task state (LangGraph `State` dict passed node→node, checkpoints/persistence per thread).
- **Long-term memory:** vector/episodic store across sessions (facts, past episodes, procedures).
- **LangGraph:** graph of nodes (functions) + edges (incl. conditional loops) + state + checkpointing — best for controlled, looped, human-in-loop agents.
- **CrewAI:** role-based agents (researcher/writer) + tasks + crew process. **AutoGen:** conversable multi-agent programmers/critics. **smolagents:** minimal code-first agents.

## 6. MCP — Model Context Protocol (S22) ★ one-liner to memorize
**"A host creates ONE client per server; servers expose THREE primitives: Tools, Resources, Prompts."**
- **Tools:** model-controlled actions (execute_query, search).
- **Resources:** application-controlled data/context (files, DB rows, via URIs like `dataset://suppliers`) — read by host/app.
- **Prompts:** user-controlled templates/snippets invoked intentionally.
- Host (app/IDE) → Client (per server) → Server (exposes tools/resources/prompts over JSON-RPC). Standardises tool integration ("USB-C for AI tools") instead of bespoke glue per tool. Your project: `app/mcp_server.py`, 6 read-only tools, no write tool at all.

## 7. Multi-Agent Orchestration (S23)
Patterns: **Supervisor/router** (one agent delegates), **sequential pipeline**, **parallel fan-out+merge**, **hierarchical**, **critic/debate** (generator + reviewer/reflection). Risks: coordination loops, cost explosion, unclear accountability — cap steps/iterations.

## 8. Agentic RAG (S24) — LangGraph tutorial loop ★
Naive RAG retrieves once blindly. Agentic RAG **grades** before answering:
```
Retrieve → Grade documents relevant? ──No──→ Rewrite query → Retrieve again (or web search)
              │Yes
              Generate → Grade answer: hallucination-free? useful? ──No──→ Regenerate with facts
```
Conditional edges + grader nodes = the "grade-then-rewrite loop" from Session 26.

## 9. Evaluation, Observability, LLMOps (S25)
Agents are non-deterministic → evaluate **trajectory** (steps/tool calls) + final answer (task success). **Tracing** (Langfuse/LangSmith): every span = prompt, tokens, latency, cost, tool args/results, errors. Observe first, then fix: dataset of test tasks, graders, human feedback, alerts on cost/latency loops.

## Must be able to explain (CO3 checklist)
☐ Chatbot/Workflow/Agent difference + when each ☐ ReAct Thought→Action→Observation ☐ Function calling flow (model proposes, runtime executes) ☐ Memory + LangGraph state ☐ MCP host/client/server + 3 primitives ☐ Agentic RAG grade-rewrite loop ☐ Tracing/eval of agents
