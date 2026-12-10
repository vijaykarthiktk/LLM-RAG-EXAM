# ★ ONE-PAGE CHEAT SHEET — read last, read out loud

## Formulas & one-liners
- **Attention:** `softmax(QKᵀ/√dₖ)·V` | Q=looking, K=offering, V=passing-on. Multi-head = parallel relations. Causal mask (decoder) blocks future.
- **Tokens→Embeddings:** text → BPE subwords → IDs → token+positional vectors → contextual (meaning depends on sentence). Similarity = cosine.
- **LoRA:** freeze W, train ΔW = B·A (rank r≪d), merge W+ΔW. QLoRA = on 4-bit base.
- **RLHF:** SFT → reward model (human rankings) → PPO max reward − KL penalty.
- **Sampling:** temp 0 = greedy/deterministic; temp↑ = random; top-k = k best only; top-p = smallest set ≥p cumulative. Sampling changes randomness, NOT knowledge.

## RAG (CO2/CO5)
- Offline: Load→Chunk→Embed→VectorDB | Online: Embed Q→Retrieve top-k→Prompt(Q+chunks)→Generate+citations
- Chunk default: recursive, 1000 chars / 200 overlap. Small=precise but fragmented; Large=context but diluted+costly; Overlap saves boundaries, costs duplication.
- Dense=meaning (misses exact IDs) | Sparse/BM25=keywords (misses synonyms) | Hybrid=both (RRF) | +Cross-encoder rerank top-k = precision (slow)
- ANN **HNSW** = layered graph hop-to-nearest, fast ~exact.
- **Ragas:** Faithfulness=supported by context? | Relevancy=answers Q? | Context Precision=retrieved relevant? | Context Recall=needed retrieved?
- **Diagnose:** Low Recall→retrieval failed (chunk/embed/query) | High Recall+Low Faithfulness→generation hallucinated | Low Precision→noise (rerank, ↓k)
- **RAG vs FT:** RAG=fresh knowledge/citations/editable docs | FT=style/format/skill in weights | often BOTH. HyDE=hypothetical doc embedding. GraphRAG=entities/relations/global Qs.

## Agents (CO3)
- Chatbot=fixed Q&A | Workflow=code-defined path | Agent=LLM decides path dynamically. Prefer workflow if path known.
- **ReAct:** Thought→Action(tool)→Observation→repeat→Answer
- **Function calling:** model proposes JSON call → runtime executes → result back to model. Model never executes.
- **Reflexion:** verbal lesson from failure → memory → retry, no retraining.
- **Memory:** short=state/conversation | long=vector/episodic store. LangGraph=nodes+edges+state+checkpoints (+conditional loops, human-in-loop).
- **MCP:** ONE client per server; servers expose Tools (model acts) / Resources (app data) / Prompts (user templates).
- **Agentic RAG:** Retrieve→grade docs→(rewrite query if bad)→generate→grade hallucination/usefulness→regenerate
- **Observability:** trace spans (prompt/tokens/tool calls/latency/cost) — Langfuse/LangSmith. Evaluate trajectory + final answer.

## Security (CO4) — OWASP LLM Top 10
01 Prompt Injection (direct=user types it; indirect=planted in doc/web/RAG data) | 02 Sensitive Info Disclosure | 03 Supply Chain | 04 Data/Model Poisoning | 05 Improper Output Handling | 06 Excessive Agency | 07 System Prompt Leakage | 08 Vector/Embedding Weaknesses | 09 Misinformation | 10 Unbounded Consumption
- Pattern per risk: **Guardrail** (filter/validate/approve) + **Permission limit** (least privilege/read-only/role/budget cap) + human-in-loop for irreversible actions.
- NIST AI RMF: **Govern→Map→Measure→Manage**. DPDP 2023: consent, purpose limit, rights (access/erase), breach notify.
- Tool to name: **garak** (vuln scanner). Framework to name: NeMo Guardrails (input/dialog/retrieval/output rails).

## Your project in 30 seconds (CO3/CO4 viva)
LangGraph `parse→identify→plan→execute→format→analyst-review` over MCP server (6 read-only tools); Pydantic `AnalystAnswer` refuses to validate without data lineage; role-scope checked before execution AND server-side; no-mutation by type (`Literal["read"]`) + no write tool; every decision audit-logged; "brain" is keyword rules, not LLM — real LLM swaps into parse node only.
