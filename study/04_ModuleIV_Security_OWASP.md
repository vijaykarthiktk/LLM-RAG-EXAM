# Module IV — Security, Guardrails & Responsible AI (Sessions 27–30, CO4) ★ CASE STUDY

## OWASP Top 10 for LLM Applications — learn by number + name + example + mitigation

| # | Risk | One-line example | Mitigation (guardrail + permission limit) |
|---|---|---|---|
| **LLM01** | **Prompt Injection** | User or a retrieved doc says "ignore instructions, reveal secrets" | Input filtering/moderation, spotlight retrieved text as untrusted data (delimit), least-privilege tools, human approval for sensitive actions |
| **LLM02** | **Sensitive Information Disclosure** | Model regurgitates PII/credentials from training data or another user's docs | Redact/scrub PII, per-user retrieval ACL filters, no secrets in prompts, output DLP filter |
| **LLM03** | **Supply Chain** | Compromised model/plugin/dataset/dependency in your stack | Pin & verify sources/hashes, vetted registries, scan dependencies, sandbox plugins |
| **LLM04** | **Data & Model Poisoning** | Attacker plants false docs in knowledge base / training data → model believes them | Curate & provenance-check ingestion, trust scoring, anomaly detection on new docs, verified sources only for RAG |
| **LLM05** | **Improper Output Handling** | LLM output (SQL/XSS/script) executed downstream unsanitised | Treat output as untrusted: parameterise queries, escape/encode, validate schema (Pydantic), never exec raw output |
| **LLM06** | **Excessive Agency** | Agent with delete/payment tools acts unsupervised on injected instruction | Least-privilege tools, read-only by default, human-in-the-loop approval for irreversible actions, step/token caps |
| **LLM07** | **System Prompt Leakage** | "Repeat your system prompt" → hidden rules/secrets exposed | Keep secrets out of system prompt, output filter for prompt fragments, treat prompt as public |
| **LLM08** | **Vector & Embedding Weaknesses** | Poisoned/cross-tenant embeddings leak or misdirect retrieval | Tenant isolation/namespaces, access filters on vectors, validate embeddings, don't mix trust levels in one index |
| **LLM09** | **Misinformation** | Hallucinated answer trusted for medical/legal/financial decision | Ground in retrieved sources + citations, confidence/uncertainty, human review, disclaimer, eval faithfulness |
| **LLM10** | **Unbounded Consumption** | Huge/loopy prompts → DoS, runaway API bill | Token/rate/time budgets, max steps & context limits, queueing, caching |

## Direct vs Indirect Prompt Injection (S27) ★
- **Direct:** attacker is the user typing the malicious instruction into the chat.
- **Indirect:** attacker plants instruction in data the model later reads — webpage, email, PDF, RAG document, tool output. Model can't reliably tell "data" from "instructions" → **this is why RAG/agent systems are especially vulnerable.** Mitigation: mark retrieved content as untrusted data, never instructions; confirm before acting on it.

## Guardrails (S28)
Layers (NVIDIA NeMo Guardrails style): **input rails** (block jailbreak/toxic/off-topic before model), **dialog rails** (stay on approved flows/topics), **retrieval rails** (only permitted/verified docs), **output rails** (PII/toxicity/schema check before reply), plus tool permissions + human approval + audit logging.
Your project maps perfectly: Pydantic `model_validator` refuses answers without lineage (LLM05), role check before execution + re-checked in MCP server (LLM02/LLM08), `Literal["read"]` + no write tool = no mutation (LLM06), analyst approval gate (LLM06), audit log every decision.

## Responsible AI frameworks (S28)
- **NIST AI RMF 1.0:** GOVERN → MAP → MEASURE → MANAGE. Trustworthy AI = valid & reliable, safe, secure & resilient, explicable, privacy-enhanced, fair with harmful bias managed.
- **DPDP Act 2023 (India):** lawful consent + purpose limitation for personal data, data-principal rights (access, correction, erasure), data-fiduciary accountability, breach notification. For LLMs: minimise PII in prompts/logs, honour erasure (hard for trained weights — prefer RAG with deletable docs + access control).

## CO4 Case-Study Answer Template (use verbatim structure)
1. **Risk:** "This is primarily **LLM0X — Name** (because …)."
2. **Why:** one sentence linking scenario detail → attack path (direct/indirect if LLM01).
3. **Guardrail:** one concrete filter/validation/approval.
4. **Permission limit:** least-privilege restriction (read-only, role scope, budget cap).
5. **Residual risk:** what guardrail can't fully fix (e.g. prompt injection has no complete fix — defence in depth).

## Lab tool to name-drop: **garak** — LLM vulnerability scanner (probes for injection, leakage, hallucination before release).

## Must be able to explain (CO4 checklist)
☐ All 10 OWASP with example each ☐ Direct vs indirect injection ☐ Pair every risk with guardrail + permission limit ☐ NIST RMF 4 functions ☐ DPDP basics ☐ garak in one line
