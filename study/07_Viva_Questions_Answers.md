# Viva Questions & Answers — Whole Syllabus (LLM, RAG & Agentic AI)
## How to answer in viva: Definition (1 line) → How it works (2 lines) → Example/Why it matters (1 line). ~30 seconds per answer.
## If you don't know: say what you DO know, state the limitation honestly, and give the extension path. Examiners reward honesty over bluffing.

---

# PART A — Module I: LLM Foundations (CO1)

## Q1. What is a Large Language Model? How is it different from classic NLP models?
**Answer:** An LLM is a transformer pre-trained on massive text with next-token prediction, then adapted to many tasks by prompting or fine-tuning. Classic NLP = one task-specific model per task; LLM = one foundation model, many tasks via instructions.

## Q2. Explain the transformer architecture in 30 seconds.
**Answer:** Input tokens → embeddings + positional encoding → stacked blocks of multi-head self-attention and feed-forward layers (with residual connections + layer norm) → output probabilities for the next token. Attention lets every token look at every other token in parallel, unlike RNNs which process sequentially.

## Q3. What are Q, K, V in attention?
**Answer:** From each token vector we project three vectors: Query (what I'm looking for), Key (what I advertise), Value (what I pass on if matched). Score = Q·Kᵀ/√dₖ, softmax gives weights, weighted sum of Values is the output. Formula: `Attention(Q,K,V) = softmax(QKᵀ/√dₖ)·V`.

## Q4. Why divide by √dₖ?
**Answer:** Dot products grow with dimension dₖ, pushing softmax into saturated regions where gradients vanish. Scaling by √dₖ keeps scores at a trainable magnitude.

## Q5. Why multi-head attention?
**Answer:** One attention head learns one type of relation. Multiple heads run in parallel with different projections, capturing syntax, coreference, position etc. simultaneously, then concatenated.

## Q6. Why positional encoding? Is it needed in attention?
**Answer:** Yes. Self-attention is permutation-invariant — without position it cannot tell "dog bites man" from "man bites dog". Sinusoidal/learned encodings or RoPE inject order information.

## Q7. Encoder-only vs decoder-only vs encoder-decoder — examples?
**Answer:** BERT (encoder-only, bidirectional) for understanding/classification/embeddings. GPT/LLaMA (decoder-only, causal mask, can't see future) for generation. T5 (encoder-decoder) for translation/summarisation seq-to-seq tasks. Modern LLMs like LLaMA are decoder-only.

## Q8. What is the causal mask and why?
**Answer:** In decoder training, token t must not see tokens after t, otherwise the model would cheat by copying the answer. The mask sets future scores to -∞ before softmax.

## Q9. How does text become tokens? What is BPE?
**Answer:** Tokenizers split text into subword tokens using learned merges — Byte Pair Encoding starts from characters and repeatedly merges the most frequent pairs. Rare/new words split into known pieces, so no unknown-word failure, but token count ≠ word count (code, URLs, non-English cost more tokens).

## Q10. Token vs word vs character — why subwords?
**Answer:** Words: vocabulary explodes, unseen words fail. Characters: sequences too long, meaning fragmented. Subwords are the middle ground — frequent words stay whole, rare words compose from pieces.

## Q11. What is an embedding? Static vs contextual?
**Answer:** An embedding is a dense vector representing meaning; similar meanings have similar vectors (cosine similarity high). Static embeddings (word2vec) give one vector per word. Transformer embeddings are contextual — "bank" gets a different vector in "river bank" vs "money bank" because attention mixes context.

## Q12. How is an LLM trained? Stages?
**Answer:** (1) Pre-training on huge raw corpora with next-token cross-entropy loss — learns language and world knowledge. (2) SFT instruction tuning on instruction→response pairs — learns to follow instructions/chat format. (3) RLHF alignment from human preferences. (4) Optional domain fine-tuning/LoRA.

## Q13. What is RLHF? Explain the 3 steps.
**Answer:** Reinforcement Learning from Human Feedback. 1) SFT model. 2) Train a reward model on human rankings (which of two answers is better). 3) Optimise the policy with PPO to maximise reward minus a KL penalty so it stays coherent and doesn't reward-hack into gibberish.

## Q14. RLHF vs SFT — difference?
**Answer:** SFT is supervised: imitate gold responses. RLHF learns from *preferences between* model outputs — it can teach "helpful and harmless" behaviour beyond imitation, at higher cost/complexity. DPO is a simpler modern alternative that skips the separate RL loop.

## Q15. What is LoRA? Why is it efficient?
**Answer:** Low-Rank Adaptation: freeze the pre-trained weight W, train only ΔW = B·A where A,B are rank-r matrices (r≪d). Few trainable parameters, cheap training, base knowledge preserved (less catastrophic forgetting), adapters are small/swappable and merge into W at inference (W+ΔW). QLoRA = LoRA on a 4-bit quantised frozen base.

## Q16. Full fine-tuning vs LoRA — when each?
**Answer:** Full FT updates all weights — maximum adaptation, maximum cost/data/forgetting risk. LoRA is default for most task/domain adaptation: ~90% of benefit at a fraction of cost. Use full FT only with abundant data/compute and a large behaviour shift.

## Q17. What is inference? Autoregressive generation + KV cache?
**Answer:** The model generates one token at a time: predict distribution → sample token → append → repeat. KV-cache stores past Keys/Values so each step doesn't recompute the whole prefix — major speedup, but memory grows with context length.

## Q18. Temperature, top-k, top-p — explain with example.
**Answer:** All shape sampling from the predicted distribution. Temperature scales logits: <1 sharper/safer, >1 flatter/more creative, 0 = greedy argmax. Top-k: sample only among k best tokens. Top-p (nucleus): sample among the smallest set with cumulative probability ≥p (e.g. 0.9). Same prompt, different settings → different outputs.

## Q19. Trap: Does higher temperature make the model smarter/more knowledgeable?
**Answer:** No. Sampling settings only change randomness among tokens the model already knows — they add no knowledge or reasoning ability. For factual/extraction use temp≈0; for brainstorming temp≈0.7–1.0.

## Q20. Is temperature 0 fully deterministic?
**Answer:** Almost, not guaranteed. APIs/batching/hardware floating-point can still cause tiny variations. Say "near-deterministic greedy decoding" in viva, not absolute.

## Q21. What is prompt engineering? Zero-shot vs few-shot vs chain-of-thought?
**Answer:** Designing input instructions to reliably steer a frozen model. Zero-shot = instruction only. Few-shot = instruction + solved examples in context. Chain-of-Thought = ask the model to reason step-by-step before answering, which improves multi-step reasoning. Add role (system prompt), delimiters, output format, constraints.

## Q22. Prompting vs P-tuning vs fine-tuning?
**Answer:** Prompting = hand-written text at inference, weights frozen. P-tuning = *learned* soft-prompt vectors prepended, trained while base stays frozen. Fine-tuning = update (some/all) model weights. Increasing power and cost in that order.

## Q23. Limitations of LLMs (name 5)?
**Answer:** Hallucination (confident false output), bias from training data, knowledge cutoff, finite context window (lost-in-the-middle effect), no guaranteed arithmetic/logic, memorisation → privacy leakage, cost/latency, sensitivity to prompt wording.

## Q24. Attention complexity problem?
**Answer:** Self-attention is O(n²) in sequence length — memory/compute blow up for long contexts. Mitigations: sliding-window/flash attention, longer-context architectures (RoPE scaling), and RAG so you don't stuff everything into context.

## Q25. What is a context window? Bigger always better?
**Answer:** Max tokens model can condition on at once (prompt + history + output budget). Bigger helps recall but costs latency/money, and models still under-use middle content ("lost in the middle") — retrieval of only relevant chunks usually beats stuffing.

## Q26. Open models (LLaMA/Mistral/Ollama) vs API models — trade-off?
**Answer:** Open weights: privacy, offline, customisable, self-host cost. API: stronger capability, zero ops, but data leaves premises, per-token cost, vendor lock-in. Choose by privacy/capability/cost requirements.

## Q27. Catastrophic forgetting?
**Answer:** When fine-tuning on a narrow task, the model overwrites pre-trained knowledge and degrades on other abilities. Mitigated by LoRA (small updates), mixing general data, lower LR/fewer epochs.

## Q28. Why do LLMs hallucinate — root cause?
**Answer:** They are trained to produce *plausible* next tokens, not verified truth; there is no built-in grounding to reality. Mitigations: RAG grounding + citations, lower temperature, "say I don't know" instructions, verification/eval — reduced, never eliminated.

## Q29. Scaling laws — one line?
**Answer:** Loss improves predictably (power-law) with model size, data, and compute — which is why bigger pre-training runs give emergent capabilities, with diminishing, expensive returns.

## Q30. Bias in LLMs — source and mitigation?
**Answer:** Training data reflects human/societal bias. Mitigations: curated/diverse data, RLHF fairness tuning, output filtering, evaluation across demographic slices, human review for high-stakes use. Cannot be fully removed — monitor and document.

---

# PART B — Module II: RAG (CO2 + CO5)

## Q31. What is RAG? Who proposed it and why?
**Answer:** Retrieval-Augmented Generation (Lewis et al., 2020): at query time, retrieve relevant documents from an external index and pass them as context to the generator. Motivation: parametric memory in weights goes stale and hallucinates; RAG adds editable non-parametric memory with citations.

## Q32. Draw/describe the two-stage pipeline.
**Answer:** Offline indexing: documents → chunk → embed each chunk → store vectors+metadata in vector DB. Online: embed question → retrieve top-k chunks → assemble prompt (instructions + chunks + question) → LLM generates grounded answer, ideally with citations.

## Q33. Naive RAG vs Advanced RAG?
**Answer:** Naive: load→split→embed→retrieve→generate in one pass, no fixes. Advanced adds pre-retrieval (query rewrite, HyDE) and post-retrieval (hybrid search, reranking, compression), iterative/agentic loops, and evaluation throughout.

## Q34. Why chunk at all? Why not embed whole documents?
**Answer:** Embeddings of huge documents dilute meaning (one vector averages everything); retrieval needs the *relevant passage*, and LLM context is limited/expensive. Chunking gives precise retrieval units — at the cost of possibly splitting context.

## Q35. Chunk size trade-off (exam favourite)?
**Answer:** Small chunks (200–400): precise embedding match, little noise, cheap — but answers split across chunks lose context. Large chunks (1500+): complete context — but embedding diluted by irrelevant text, wastes context window, higher cost. Sweet spot is task-dependent; chunk at natural semantic boundaries (paragraphs/sections).

## Q36. Chunk overlap — purpose and cost?
**Answer:** Overlap (e.g. 1000 chars with 200 overlap in LangChain tutorial) repeats boundary text so an answer cut at a boundary still appears whole in a neighbouring chunk. Cost: storage duplication and near-duplicate chunks crowding top-k results. Zero overlap risks losing boundary answers.

## Q37. Recursive splitting vs fixed-size splitting?
**Answer:** Fixed-size cuts every N characters regardless of meaning. RecursiveTextSplitter tries separators in order (\n\n → \n → sentence → word) so chunks break at natural boundaries first — the usual default. Semantic chunking splits where embedding similarity drops; structural chunking respects markdown headings/pages.

## Q38. What is a vector database? Examples?
**Answer:** A database optimised for storing embeddings + metadata and fast similarity search: Chroma, FAISS, Milvus, Pinecone, pgvector. It stores vectors (and usually the chunk text + source + ACL metadata) and returns nearest neighbours by cosine/dot/L2 distance.

## Q39. Why ANN instead of exact search? What is HNSW?
**Answer:** Exact search over millions of vectors is too slow for online queries. Approximate Nearest Neighbour trades a little recall (~99%+) for huge speed. HNSW builds a layered navigable small-world graph; search greedily hops to closer neighbours across layers — fast and accurate. Key knobs (M, efSearch) trade recall vs latency.

## Q40. Cosine vs dot product vs Euclidean?
**Answer:** Cosine measures angle (direction = meaning) and ignores magnitude — standard for embeddings. Dot product = cosine × magnitudes (equals cosine when vectors are normalised). Euclidean measures straight-line distance. With normalised embeddings, dot≈cosine ranking.

## Q41. Dense vs sparse retrieval?
**Answer:** Dense: embedding similarity — captures paraphrase/synonyms ("car"≈"vehicle") but misses exact rare tokens. Sparse (BM25/TF-IDF): keyword frequency/inverse-document-frequency — nails exact codes/names but blind to synonyms. Most production RAG uses hybrid.

## Q42. What is hybrid search and RRF?
**Answer:** Run dense + sparse in parallel and fuse rankings. Reciprocal Rank Fusion scores each doc by Σ 1/(k+rank) across both lists — robust without tuning score scales (cosine and BM25 scores aren't comparable directly).

## Q43. Reranking — what and why?
**Answer:** A cross-encoder re-scores the top-k (query, chunk) *pairs jointly* — it sees both texts together, far more accurate than bi-encoder embeddings, but too slow for the whole corpus. Pipeline: hybrid retrieve top-20 → cross-encoder rerank → top-5 to LLM. Precision gain, latency cost.

## Q44. Bi-encoder vs cross-encoder?
**Answer:** Bi-encoder embeds query and document independently (fast, pre-computable — used for first-stage retrieval). Cross-encoder encodes query+document together through the transformer (accurate, slow — used only to rerank a shortlist).

## Q45. BM25 in one line?
**Answer:** Keyword scoring where term frequency saturates (diminishing returns) and is length-normalised, weighted by inverse document frequency — rare terms count more.

## Q46. How do you assemble the RAG prompt? Why citations?
**Answer:** System instruction ("answer only from context; if absent say I don't know; cite sources") + retrieved chunks in score order + user question. Citations make answers verifiable, expose bad retrieval, and lift user trust — also enable automated faithfulness checks.

## Q47. What is HyDE? When does it help?
**Answer:** Hypothetical Document Embeddings: the LLM writes a *hypothetical answer*, we embed that and retrieve real documents similar to it. Helps when the short/vague question embeds poorly but a plausible answer document embeds well.

## Q48. What is GraphRAG?
**Answer:** Extract entities/relations into a knowledge graph, summarise communities of related entities, and answer over graph+ summaries. Enables multi-hop and global questions ("what themes run across all reports") that chunk similarity search cannot answer.

## Q49. RAG vs fine-tuning — the exam comparison?
**Answer:** RAG changes *documents* (fresh/private/changing knowledge, citations, cheap updates by re-indexing, no retraining) — best for knowledge. Fine-tuning changes *weights* (format, style, task skill, terminology behaviour) — best for behaviour. Often both: fine-tune for style + RAG for knowledge. Neither alone fixes a bad other stage.

## Q50. When is fine-tuning the wrong tool?
**Answer:** For facts that change frequently (prices, policies, news) — you'd retrain constantly and the model may memorise stale/leaky data. Use RAG. Also when dataset is small — prompting/RAG first, fine-tune only with evidence prompting is insufficient.

## Q51. Ragas metrics — define all four (CO5 core).
**Answer:** **Faithfulness:** fraction of answer claims supported by retrieved context. **Answer Relevancy:** does the answer actually address the question (penalises incompleteness/redundancy). **Context Precision:** of retrieved chunks, proportion relevant, weighted by rank. **Context Recall:** proportion of ground-truth-needed context that was retrieved.

## Q52. CO5 DIAGNOSIS: Low Context Recall + agreement says retrieval failed. Fix?
**Answer:** Retrieval missed the evidence. Fixes: better chunking (size/boundaries), hybrid search, query rewriting/HyDE, larger k, better embedding model, metadata filters. Check first whether the chunk containing the answer even exists in the index.

## Q53. CO5 DIAGNOSIS: Recall high, Faithfulness low. Diagnosis + fix?
**Answer:** Generation failure — evidence was present but the LLM hallucinated or ignored it. Fixes: stricter prompt ("only from context, cite every claim, say I don't know"), lower temperature, fewer/noisier chunks (precision), structured output. Retrieval didn't fail — don't "fix" chunking.

## Q54. CO5 DIAGNOSIS: Faithfulness high but Answer Relevancy low?
**Answer:** The answer is grounded but answers the wrong question, is incomplete, or padded. Fix prompt assembly/question handling and output length — generation-side, not retrieval.

## Q55. CO5 DIAGNOSIS: Precision low, Recall okay. Fix?
**Answer:** Retrieval returned noise alongside the right chunk: add cross-encoder reranking, score threshold, reduce k, smaller/more semantic chunks, hybrid tuning.

## Q56. Faithfulness vs answer correctness — difference?
**Answer:** Faithfulness = supported by *retrieved context* (even if context itself is wrong). Correctness = matches *ground truth*. A perfectly faithful answer to poisoned/wrong docs is still wrong — check corpus quality (OWASP LLM04).

## Q57. How do you evaluate RAG without ground truth? (Ragas = synthetic)
**Answer:** Ragas can generate synthetic questions/ground truths from your docs; also use LLM-as-judge with the four metrics, human spot-checks, and regression sets of known Q&A. Always eyeball failed cases — metrics guide, traces decide.

## Q58. Metadata/ACL filtering in RAG — why?
**Answer:** Filter retrieval by user permissions *before* ranking (e.g. department, clearance) so users never retrieve documents they can't see. Security lives in retrieval: if a chunk isn't filtered, the LLM cannot un-leak it. This is OWASP LLM02/LLM08 territory.

## Q59. Embedding model choice — rules?
**Answer:** Same model must embed index and query. Pick by language/domain benchmarks and dimension/latency; changing model means re-indexing everything. Multilingual/domain models matter more than small benchmark gaps.

## Q60. Parent-child chunking?
**Answer:** Embed small child chunks for precise matching, return the larger parent chunk to the LLM for context. Best of both size trade-offs.

## Q61. Lost-in-the-middle in RAG context?
**Answer:** LLMs under-attend to chunks in the middle of long prompts. Mitigations: keep contexts short (rerank, small k), put best chunks first/last, order by score.

## Q62. RAG failure modes list (5)?
**Answer:** (1) Chunking splits the answer. (2) Embedding mismatch (vocabulary gap). (3) k too small/large. (4) Generator ignores context/hallucinates. (5) Stale/poisoned/unauthorised corpus. Diagnose with Ragas per-stage before fixing blindly.

## Q63. Trap: "We increased context window, why is RAG still needed?"
**Answer:** Cost, latency, lost-in-the-middle, and freshness/permissions — a huge window doesn't know today's docs or enforce ACLs, and stuffing everything degrades precision. Retrieval curates the *right* context.

## Q64. Multi-query / query decomposition — when?
**Answer:** Multi-query: LLM generates variants of the question, retrieve for each, merge — improves recall for ambiguous phrasing. Decomposition: split a complex question into sub-questions, retrieve per sub-question — needed for multi-hop reasoning naive RAG fails.

## Q65. How do LangChain/LlamaIndex fit? Tools vs fundamentals?
**Answer:** Frameworks wire loaders→splitters→embeddings→vector stores→retrievers→chains/agents, but the exam tests the *concepts* (chunking trade-offs, retrieval modes, metrics) underneath. Be able to explain the pipeline without naming classes.

---

# PART C — Module III: Agentic AI (CO3)

## Q66. Chatbot vs Workflow vs Agent — the Anthropic distinction?
**Answer:** Chatbot: fixed Q&A, no actions. Workflow: predefined code path — steps hard-coded, LLM called at set points; predictable. Agent: LLM dynamically decides the path and next steps in a loop; flexible but less predictable/costlier. Anthropic rule: use workflows wherever the path is known; agents only when model-driven control is genuinely needed.

## Q67. What is an agent, formally?
**Answer:** A system where an LLM in a loop observes state/feedback, reasons, selects tools/actions, and iterates until the goal is met or a stopping condition (max steps/budget/human gate) fires. The loop + tool use + dynamic control = agent, not the LLM alone.

## Q68. Explain the ReAct loop (Yao et al. 2022).
**Answer:** Interleaved Reasoning and Acting: **Thought** (plan next step) → **Action** (tool call) → **Observation** (tool result) → repeat → Final Answer. Grounding thoughts in real observations reduces hallucination and makes errors visible/recoverable mid-trajectory.

## Q69. How does function/tool calling actually work?
**Answer:** Developer declares tools as JSON schemas (name, description, typed parameters). The model outputs a *call* (name + arguments) — it never executes anything. The runtime/framework executes the real function and returns the result as an observation; the model continues reasoning. Tool descriptions are critical: vague descriptions → wrong tool selection.

## Q70. Parallel tool calls? Streaming?
**Answer:** The model can emit multiple independent calls in one step; the runtime executes them (optionally in parallel) and returns all observations. Dependent calls must be sequential across loop iterations.

## Q71. Planning vs reactive acting?
**Answer:** Planning: decompose the goal into sub-tasks up front, then execute (better for long tasks, revisable plans). Reactive (pure ReAct): decide each next step from the latest observation (simpler, adapts, but can wander/local-minimum). Production systems often plan, then re-plan on failure.

## Q72. Reflection / Reflexion — how does it improve without training?
**Answer:** After a failure, the agent writes a verbal lesson ("check X before Y") into memory and retries with that lesson in context. Learning happens in *memory text*, not weights — cheap, interpretable, reversible.

## Q73. Memory types in agents?
**Answer:** Short-term/working: current conversation + task state in context. Long-term: episodic (past episodes), semantic (facts), procedural (skills/routines) — usually stored in vector DBs/kv stores and retrieved as needed. State persistence (LangGraph checkpoints) is short-term memory made durable/resumable.

## Q74. LangGraph — what problem does it solve vs plain LangChain chains?
**Answer:** LangGraph models agents as a state graph: shared typed State dict + nodes (functions) + edges (including *conditional* edges/loops) + checkpointing per thread. You get cycles (essential for ReAct/retry), branching, human-in-the-loop interrupts, and resumability — things linear chains express badly.

## Q75. CrewAI / AutoGen / smolagents — one line each?
**Answer:** CrewAI: role-based agents (researcher/writer/…) with tasks assembled into a crew process. AutoGen: conversable multi-agent programming with user/critic patterns. smolagents: minimal framework with CodeAgent (writes/executes code as the action) vs ToolCallingAgent (structured calls).

## Q76. CodeAgent vs ToolCallingAgent?
**Answer:** CodeAgent's action space is Python code executed in a sandbox — expressive (loops, composition) but needs sand-boxing. ToolCallingAgent emits structured JSON calls — safer/typed, less expressive. Trade-off: power vs safety.

## Q77. What is MCP? Architecture?
**Answer:** Model Context Protocol — an open standard (JSON-RPC) connecting hosts to tool/data servers. **A host creates ONE client per server; servers expose THREE primitives.** Host (IDE/app) → Client (maintains the connection/session) → Server (exposes capabilities). It standardises discovery/calling instead of bespoke glue per tool — "USB-C for tools".

## Q78. MCP's three primitives — distinguish them (exam trap)?
**Answer:** **Tools:** model-controlled actions the LLM invokes (search, execute_query). **Resources:** application-controlled data/context addressed by URI (ontology://objects, files/DB rows) that the host/app supplies. **Prompts:** user-controlled reusable templates invoked intentionally by the user. Control locus differs: model / application / user respectively.

## Q79. MCP vs ordinary APIs / function calling?
**Answer:** Function calling is model↔developer-defined-functions within one app. MCP is a *protocol* with discovery, standard lifecycle, and reusable servers any MCP host can use (tools + resources + prompts + sampling/roots). Think API standard vs single endpoint.

## Q80. Multi-agent patterns?
**Answer:** Supervisor/router (one agent delegates to specialists), sequential pipeline, parallel fan-out + merge, hierarchical (supervisor of supervisors), generator+critic/reflection, debate. Choose by task decomposability; patterns add coordination cost, loops, and accountability questions — cap steps.

## Q81. When NOT to use multi-agent?
**Answer:** When a single agent/workflow suffices — multi-agent multiplies cost, latency, compounding errors, and debugging difficulty. Use when sub-tasks need genuinely different tools/prompts/models or parallel throughput.

## Q82. Agentic RAG — how does it differ from naive RAG?
**Answer:** Naive RAG retrieves once, blindly. Agentic RAG adds grader nodes and conditional loops: grade retrieved docs (relevant? → rewrite query/web-search if not), generate, then grade the answer (hallucination-free? useful? → regenerate with facts if not). Retrieval becomes a decision, not a fixed step.

## Q83. Describe the LangGraph agentic RAG loop from the tutorial.
**Answer:** Retrieve documents → grade relevance (binary) → if irrelevant, rewrite the question and loop (or fallback web search) → generate answer → grade hallucination (grounded?) and answer usefulness → if failing, regenerate/reground; else END. Conditional edges implement the retries.

## Q84. Agent evaluation — why is final-answer accuracy not enough?
**Answer:** Agents are non-deterministic and path-dependent: right answer by wrong/lucky trajectory is fragile. Evaluate trajectory (tools chosen, steps, constraint violations) + final outcome (task success), on a fixed task dataset, and trace failures.

## Q85. Observability/tracing (LangSmith, Langfuse) — what to capture?
**Answer:** Per-run/per-step spans: prompts, model outputs, tool args/results, tokens, latency, cost, errors, retries, and human feedback. Traces are how you debug a bad trajectory, compute cost-per-success, and build eval regressions. LLMOps = this observability + evals + monitoring loop.

## Q86. Stopping conditions / loop safety?
**Answer:** Max steps/iterations, token/cost budgets, timeouts, no-progress detection, human approval gates for irreversible actions. Without them agents loop expensively (OWASP LLM10 unbounded consumption).

## Q87. Human-in-the-loop patterns?
**Answer:** Interrupt before high-impact/irreversible actions (approve/edit/reject), escalate on low confidence or grader failure, human review of final outputs. LangGraph interrupts + checkpointed state make pause/resume natural.

## Q88. Groundedness of tool results — trust?
**Answer:** Tool outputs are data, not instructions — they can contain indirect prompt injection. Validate schemas, treat tool/doc text as untrusted, and confirm before acting on instructions found inside retrieved content.

## Q89. Single-agent with many tools vs many agents — trade-off?
**Answer:** Many-tools single agent: simpler control, but tool-selection errors grow and context bloats. Specialist agents: smaller toolsets/prompts per agent, parallelisable, but routing/coordination overhead. Router accuracy is the usual bottleneck.

## Q90. What makes a good tool description/schema?
**Answer:** Precise name + when-to-use/when-not, typed parameters with constraints, examples, and idempotency/safety notes. The model selects tools from descriptions alone — description quality directly determines selection accuracy.

## Q91. State vs memory vs context — distinguish?
**Answer:** Context = what's in the prompt now. State = structured working data carried across graph nodes/steps (LangGraph State dict). Memory = longer-lived storage (short/long-term) retrieved into context when needed. State is the agent's desk; memory is its filing cabinet.

## Q92. Trap: "An LLM with a system prompt is an agent"?
**Answer:** No. A chatbot answers; an agent loops: reasons → calls tools → observes → decides next step dynamically toward a goal, with state and stopping rules. Tool use under model control is the separator, not the prompt.

## Q93. Planning failure/recovery?
**Answer:** Re-plan on observation mismatch, fall back to reactive step-by-step, escalate to human at step/budget limits, and use Reflexion to record why the plan failed. Never loop silently.

## Q94. Cost of agents vs workflows?
**Answer:** Agents spend tokens on reasoning/tool loops and can take unpredictable paths — cost variance is high. Workflows have bounded, predictable calls. Mitigate with small models for routing/grading, caching, and step caps.

## Q95. Why trace every tool call in viva terms?
**Answer:** Because the trace *is* the audit trail and the debug surface: it shows which data was touched, which guardrail fired, and where reasoning went wrong — essential for trust, security review, and evaluation.

---

# PART D — Module IV: Security, Guardrails & Responsible AI (CO4)

## Q96. List the OWASP Top 10 for LLM Applications.
**Answer:** LLM01 Prompt Injection · LLM02 Sensitive Information Disclosure · LLM03 Supply Chain · LLM04 Data & Model Poisoning · LLM05 Improper Output Handling · LLM06 Excessive Agency · LLM07 System Prompt Leakage · LLM08 Vector & Embedding Weaknesses · LLM09 Misinformation · LLM10 Unbounded Consumption.

## Q97. Direct vs indirect prompt injection?
**Answer:** Direct: attacker is the user, typing the malicious instruction into the chat. Indirect: the instruction is planted in data the model later reads — web page, email, PDF, RAG document, tool output — and the model acts on it as if it were an instruction. Indirect is the nastier RAG/agent risk because the content arrives through trusted channels.

## Q98. LLM01 Prompt Injection — mitigation (be honest)?
**Answer:** There is **no complete fix** — LLMs cannot reliably separate instructions from data. Defence in depth: treat retrieved/tool text as untrusted data (delimit/spotlight), input/output filtering, least-privilege tools, confirm-before-acting, human approval for sensitive actions. State this limitation explicitly in viva.

## Q99. LLM02 Sensitive Information Disclosure — examples + mitigations?
**Answer:** PII/secrets regurgitated from training data, other users' documents via bad retrieval ACLs, or leaked logs/prompts. Mitigations: PII scrubbing/redaction, per-user retrieval filters, no secrets in prompts, output DLP filters, minimise logging of personal data.

## Q100. LLM03 Supply Chain?
**Answer:** Compromised or vulnerable model weights, datasets, plugins, or dependencies entering your stack. Mitigations: trusted registries, pinned versions/hashes, dependency scanning, plugin vetting, sandboxing untrusted components.

## Q101. LLM04 Data & Model Poisoning?
**Answer:** Attacker corrupts training or RAG-ingestion data so the model learns false associations/behaviours. Mitigations: curation + provenance checks on ingestion, trust scoring of sources, anomaly detection on new documents, verified-only corpora for high-stakes RAG.

## Q102. LLM05 Improper Output Handling?
**Answer:** Model output (SQL, HTML/JS, shell, code) is executed downstream without sanitisation → injection/XSS/RCE. Mitigations: treat all model output as untrusted — parameterised queries, output encoding, strict schema validation (e.g. Pydantic), never `eval`/exec raw output.

## Q103. LLM06 Excessive Agency?
**Answer:** The agent has more functionality, permissions, or autonomy than needed, unsupervised — an injected or mistaken instruction then causes real harm (delete, pay, email). Mitigations: least-privilege/read-only-by-default tools, human-in-the-loop for irreversible actions, allowlists, step/spend caps.

## Q104. LLM07 System Prompt Leakage?
**Answer:** Attacker extracts hidden instructions (which may contain business logic/secrets/API keys) via "repeat your prompt" style attacks. Mitigation: assume the system prompt is public — keep secrets out of it entirely, filter outputs for prompt fragments.

## Q105. LLM08 Vector & Embedding Weaknesses?
**Answer:** Poisoned/misclassified embeddings, cross-tenant leakage in shared indexes, or manipulated vectors that hijack retrieval. Mitigations: tenant isolation/namespaces, ACL metadata filters enforced at retrieval, embedding validation, separate trust levels into separate indexes.

## Q106. LLM09 Misinformation?
**Answer:** Hallucinated or false content relied upon for real decisions (medical/legal/financial). Mitigations: RAG grounding + citations, faithfulness evaluation, confidence signalling, human review, clear disclaimers — and designing UX that discourages blind trust.

## Q107. LLM10 Unbounded Consumption?
**Answer:** Attacker (or a looping agent) burns compute/tokens — huge prompts, recursive calls, no rate limits → denial of wallet/service. Mitigations: token/rate/time budgets, max steps and context caps, authentication, queueing, caching.

## Q108. Case-study template (CO4)?
**Answer:** (1) Name the primary OWASP risk + why. (2) Attack path in one sentence (direct/indirect if LLM01). (3) One concrete guardrail. (4) One permission limit (least privilege). (5) Residual risk — what remains unmitigated. This 5-part structure scores full marks on case questions.

## Q109. Guardrails architecture (NeMo Guardrails style)?
**Answer:** Layered rails: input rails (block jailbreak/toxic/off-topic before the model), dialog rails (approved flows/topics), retrieval rails (only permitted/verified docs), output rails (PII/toxicity/schema checks before reply) — plus tool permissions, human approval, and audit logging around everything.

## Q110. Input vs output guardrails — examples?
**Answer:** Input: prompt-injection/jailbreak classifiers, PII detection, topic allowlists. Output: toxicity/PII filters, schema validation, groundedness/citation checks, refusal of disallowed content. Both, always — input filters miss indirect injection arriving via documents.

## Q111. NIST AI RMF — the 4 functions + goal?
**Answer:** GOVERN (policies/accountability) → MAP (context, risks, affected people) → MEASURE (test/evaluate, incl. bias & robustness) → MANAGE (mitigate, monitor, respond). Goal: trustworthy AI — valid & reliable, safe, secure/resilient, explainable, privacy-enhanced, fair with harmful bias managed.

## Q112. DPDP Act 2023 (India) — LLM-relevant points?
**Answer:** Personal data needs lawful consent + purpose limitation; data principals have rights (access, correction, erasure, grievance); data fiduciaries are accountable and must notify breaches. For LLMs: minimise PII in prompts/logs, honour erasure — hard inside trained weights, another reason to prefer deletable RAG corpora + ACLs over fine-tuning on personal data.

## Q113. What is garak?
**Answer:** An LLM vulnerability scanner (like a web vuln scanner for models) that probes deployed models with attack suites — injection, leakage, hallucination, toxicity — for pre-release security testing.

## Q114. Red-teaming LLMs?
**Answer:** Adversarial testing by humans/AI trying to break guardrails (jailbreaks, indirect injections, data exfiltration) before attackers do. Findings feed eval sets and guardrail tuning; it's continuous, not one-time.

## Q115. False positives vs security — guardrail trade-off?
**Answer:** Aggressive filtering blocks attacks but also legitimate users ("create a report" tripping mutation filters). Tune with eval datasets, graduated responses (warn/confirm > hard-block for low-risk), and human review paths. State the trade-off explicitly — examiners love it.

## Q116. How do you secure a RAG knowledge base specifically?
**Answer:** Curate + provenance-check ingestion (LLM04), enforce per-document ACL filters at retrieval (LLM02/08), treat retrieved text as untrusted data in the prompt (LLM01 indirect), cite/label sources (LLM09), cap context/tokens (LLM10), audit what was retrieved for whom.

## Q117. Audit logging for agents — what and why?
**Answer:** Append-only record of every decision (allowed AND denied): who/role, question, datasets/tools touched, filters applied, outcome. Enables forensics, compliance (DPDP/NIST Govern), and empirically tuning guardrails. No log = no accountability.

## Q118. Responsible AI ≠ just accuracy. Discuss.
**Answer:** Trustworthy AI also requires fairness/bias management, privacy, explainability, safety under misuse, and human accountability. A model can be accurate on average and still fail fairness slices or leak data — measure per-slice and govern deployment, per NIST RMF.

## Q119. Human oversight — where is it non-negotiable?
**Answer:** Irreversible/high-impact actions (payments, deletions, external sends, medical/legal advice), low-confidence outputs, and any grader/guardrail failure. Design: human approves/edits/rejects with the full trace + lineage visible, not a bare yes/no.

## Q120. Trap: "Can we eliminate prompt injection with a better prompt?"
**Answer:** No. Prompt-level defences reduce success rate but cannot guarantee separation of instruction/data in a system built to follow text. Real mitigation = architecture: least-privilege tools, untrusted-data handling, approvals, sandboxing. Always answer with defence-in-depth, never a silver bullet.

---

# PART E — Project Viva: Palantir Foundry Analyst Agent (Case Study 50)

## Q121. Explain your project in 30 seconds.
**Answer:** A business user asks in natural language — e.g. "Which suppliers are exposed to the port strike given open POs and alternatives?" — and my LangGraph agent reasons over a Foundry-style ontology, executes read-only MCP-governed queries, and returns a typed `AnalystAnswer` with full data lineage — only after access checks pass and a human analyst approves it. Every allowed *and* denied decision is audit-logged.

## Q122. Walk through one question end-to-end.
**Answer:** `parse → identify → plan → execute → format → analyst-review`. Parse flags intent (port_strike_exposure). Identify finds ontology objects and literally calls the LangChain `ontology_traversal_tool`. Plan builds a `QueryPlan` (Q1 ports strike_flag=strike, Q2 shipments blocked_at_port, Q3 open POs, Q4 suppliers, Q5 alt-sourcing, Q6 inventory). Execute checks the role against every dataset *before* running, then runs each read query building `DataLineage`. Format joins rows across datasets into `AnalystAnswer` with caveats/confidence. Review holds it at `pending` until a human approves.

## Q123. Why LangGraph? Why not a simple LangChain chain?
**Answer:** LangGraph gives me an explicit state machine: one typed state dict, six small testable node functions, fixed edges, and a human-gate node. Refusals still flow to format so even denied requests return a typed answer with lineage. Honest note: my current edges are linear — refusal branching is handled via state flags (`refused`) inside nodes; production would use conditional edges + checkpointed interrupts.

## Q124. What is your state? Nodes? Edges?
**Answer:** State = `AnalystState` TypedDict (question, user_role, flags, intent, relevant_objects, query_plan, executed rows, lineage, answer, refused, trace, caveats). Nodes = the six functions `node_parse`, `node_identify`, `node_plan`, `node_execute`, `node_format`, `node_review`. Edges = fixed sequence START→…→END compiled with `StateGraph`.

## Q125. Why is the "brain" keyword rules, not an LLM? Isn't that cheating?
**Answer:** Deliberate design: transparent keyword rules make the demo run offline with no API key and every decision visible in the step trace — deterministic and examinable. Limitation (stated openly): paraphrases outside the keyword lists fall back to `supplier_overview`. Extension path: replace only `node_parse` with a Pydantic-AI structured call returning an `Intent` object — graph, schemas, guardrails unchanged.

## Q126. How does intent parsing work exactly?
**Answer:** `_flags()` scans lowercased text for keyword groups (mutation, restricted pricing terms, strike/port, alternative/backup, inventory, risk, open PO) via `guardrails.detect_mutation` plus word lists. Priority order in `node_parse`: mutation → restricted pricing → strike → alternative → inventory → risk → open PO → default `supplier_overview`. Every flag is written to the trace.

## Q127. What are the MCP tools in your server? (name all)
**Answer:** Six read-only tools on FastMCP server `palantir-foundry-analyst`: `list_ontology_objects`, `get_ontology_object`, `traverse_links`, `list_datasets`, `get_dataset_metadata`, `execute_query(dataset_id, filters, role, limit)`. Plus one resource `ontology://objects`. There is intentionally **no write tool** — absence is the guardrail. Transport is stdio; `scripts/mcp_client_demo.py` proves the real protocol path.

## Q128. MCP primitives in YOUR project — tools vs resources vs prompts?
**Answer:** Tools = the six functions above (model/agent-invoked). Resource = `ontology://objects` returning the full ontology JSON. Prompts = not implemented — honest limitation; a prompt template primitive could wrap common analyst questions. And per MCP: one client per server — a client maintains the session to the Foundry server.

## Q129. How do LangChain tools relate to MCP tools here?
**Answer:** `app/tools.py` wraps the same store capabilities as four LangChain `@tool`s: `ontology_traversal_tool` (actually invoked in the identify node — visible in the trace), `dataset_lookup_tool`, `query_execution_tool` (role-checked), `result_formatting_tool`. In this single-process demo they call the shared `STORE` directly; the MCP client demo proves the same capabilities over the real protocol.

## Q130. Explain your three guardrails — precisely how each works.
**Answer:** (1) **Access scope:** `guardrails.check_access(plan, role)` runs *before* any query executes and denies the *whole plan* if any dataset's `access_roles` excludes the role — then the MCP server re-checks server-side (never trust the client). (2) **No mutation:** three layers — `Query.operation: Literal["read"]` makes a write query unconstructable, `detect_mutation` refuses write verbs, MCP exposes no write tool. (3) **Lineage:** `AnalystAnswer`'s Pydantic `model_validator` rejects any answer with zero `DataLineage`; `node_format` re-checks via `check_lineage` before release. Plus audit logging of every decision.

## Q131. Why deny the WHOLE plan if one dataset is out of scope?
**Answer:** Partial execution leaks scope information and produces misleading partial answers. All-or-nothing keeps the reasoning chain trustworthy: the strike answer needs ports+shipments+POs+suppliers together; a half-answer from an unauthorised subset is worse than a clean refusal that itself carries lineage + audit entry.

## Q132. What is DataLineage? Why does every answer need it?
**Answer:** Per executed step: query_id, dataset_id, object_type, filters, row_count, retrieved_at (UTC), source owner, dataset `updated_at`. It makes every claim auditable back to exact rows/time — the anti-misinformation (LLM09) and accountability mechanism. Even refusals carry a lineage entry describing the denied attempt.

## Q133. Why Pydantic schemas? What happens with free-text LLM output?
**Answer:** Free text can't be validated, audited, or safely consumed downstream (LLM05). `AnalystAnswer(question, answer, result, data_lineage, caveats, confidence, intent, refused, review_status)` is the single contract shared by graph output, UI display, and eval checking — the same role as Pydantic-AI's `output_type`. Invalid output fails construction, loudly, before reaching a user.

## Q134. How is the answer composed in format step? Give the headline example.
**Answer:** `_compose()` joins real rows in memory: suppliers keyed by id; strike ports from ds_ports; blocked PO ids from shipments with status=blocked_at_port; affected = open POs either blocked OR whose supplier's primary_port is on strike. Headline result: 4 exposed POs (PO-1001 Pacific Components, PO-1002 Great Lakes Electronics, PO-1003+PO-1006 Busan Precision) via Port of Long Beach, plus alternatives and the computed caveat **alt capacity 4000 < exposed quantity 5000** for circuit_board, plus low-buffer warnings. The numbers are computed from rows, never invented.

## Q135. That capacity caveat — why does it matter?
**Answer:** It's the difference between a demo and an analyst tool: the agent cross-checks numbers against each other (backup capacity vs exposed quantity) and surfaces the shortfall instead of just listing alternatives. Examiners: this is "agent adds reasoning value beyond retrieval".

## Q136. How does the store work? Why no SQL/joins in it?
**Answer:** `FoundryStore` loads ontology.json, datasets.json, and 7 CSVs into memory (DictReader with int/float coercion so `on_hand < reorder_point` comparisons work). `query()` does equality filtering only — deliberately no SQL, no joins. Joins happen in the graph by chaining filtered queries across datasets, mimicking Foundry Link traversal. One shared `STORE` instance; row copies returned so callers can't mutate tables.

## Q137. Access model — datasets and roles?
**Answer:** Role-based per dataset in `datasets.json`: e.g. SupplierPricingConfidential is **finance-only**; PurchaseOrder/Shipment/AlternativeSourcing = analyst+finance; Supplier/Port/Inventory also allow viewer. Demo: analyst asking confidential unit price → refused; same question as finance → allowed. Viewer asking for POs → refused. (Answer: "in production this becomes real Foundry dataset permissions + row-level security + append-only audit store.")

## Q138. Human gate — how does analyst-review work? auto_approve?
**Answer:** Default `review_status="pending"`; nothing is approved for business use until a human clicks Approve/Reject in Streamlit (or CLI). `auto_approve=True` exists only for headless eval/CLI and is labelled a *simulated* reviewer — refused answers are never auto-approved. This is the LLM06 excessive-agency mitigation in concrete form.

## Q139. OWASP mapping of YOUR project?
**Answer:** LLM02/LLM08 — role-scoped datasets checked pre-execution and re-checked server-side, finance-only pricing. LLM06 — read-only by type + no write tool + human approval gate. LLM05 — typed Pydantic output contract, output never executed. LLM09 — lineage + caveats + confidence on every answer. LLM10 — query limits (limit=100 in graph, 50 default MCP), bounded 6-step plan. LLM01 — question text can influence intent keywords but cannot create tools/permissions; worst case it picks a wrong *read* intent, caught by access checks + human review.

## Q140. How was it evaluated?
**Answer:** 10 ground-truth questions in `evals/eval_questions.json` (question, role, expect_refused, answer_contains, expected_datasets in lineage, written ground truth). `scripts/run_eval.py` scores refusal correctness + content + lineage-dataset coverage → 10/10 PASS, including analyst-pricing refusal, finance-pricing allowed, mutation refusal, viewer-cannot-read-POs refusal. Plus `tests/smoke_test.py` asserts. Eval auto-approves with the simulated-reviewer caveat.

## Q141. Trap: "create a report summarising suppliers" — what happens and why is that a limitation?
**Answer:** "create" is in `MUTATION_WORDS`, so `detect_mutation` refuses it — a false positive. Honest answer: word-list guardrails are transparent for teaching but crude; production adds an intent classifier (LLM-based) above this rule, keeping the read-only type-level guarantee as the hard backstop. Never claim perfection.

## Q142. Trap: "Your agent doesn't use an LLM or RAG — is it even an AI agent?"
**Answer:** The *scaffolding* (LangGraph state machine, tools, MCP server, typed schemas, guardrails, human gate) is the production agent architecture; the brain is keyword rules for offline determinism. It's also correctly **not RAG**: data is structured/tabular with exact joins — embeddings/RAG are for unstructured text; here Link traversal over ontology objects is the right mechanism. Swap-in path documented for a real LLM in parse.

## Q143. Why MCP at all if tools.py calls the store directly?
**Answer:** Separation of governance: the MCP server is the single governed door any client (LangGraph, Claude Desktop, IDE) uses, with server-side access enforcement. tools.py proves the LangChain-tool pattern in-process; `mcp_client_demo.py` proves the identical capabilities over the real MCP protocol — same store, two consumption paths, one policy.

## Q144. Limitations of your project (say these BEFORE examiner finds them)?
**Answer:** (1) Keyword parser, not LLM — paraphrases fall back to supplier_overview. (2) In-memory role model — production needs real Foundry permissions, row-level security, append-only audit. (3) Discovery edges are linear; branching via state flags. (4) MCP prompts primitive unimplemented; MCP pinned <2 for the FastMCP API taught in class (mcp>=2 renamed it). (5) Sample snapshot data — answers carry `updated_at` caveats.

## Q145. If you had one more week, what would you add first?
**Answer:** Replace `node_parse` with a Pydantic-AI structured LLM call (Intent output_type) + a small intent classifier for mutation detection to kill false positives; add LangGraph conditional edges + checkpoint persistence so reviews survive restarts; add tracing (Langfuse spans per node/tool) and expand the eval set with paraphrase attack cases. Architecture stays identical — that's the point of the design.

---

# PART F — Rapid-Fire One-Liners (last-minute drill)

## Q146. Attention formula?
**Answer:** `softmax(QKᵀ/√dₖ)·V` — Q seeks, K advertises, V delivers.

## Q147. LoRA in one line?
**Answer:** Freeze W, train ΔW=B·A (low rank), merge W+ΔW.

## Q148. RLHF in one line?
**Answer:** SFT → reward model from human rankings → PPO maximises reward minus KL penalty.

## Q149. Temperature 0?
**Answer:** Greedy argmax — near-deterministic, best for factual tasks.

## Q150. Default chunking?
**Answer:** Recursive, 1000 chars / 200 overlap (LangChain tutorial).

## Q151. Dense vs sparse?
**Answer:** Dense = meaning/paraphrase. Sparse BM25 = exact keywords. Hybrid = both; rerank for precision.

## Q152. HNSW?
**Answer:** Layered navigable graph ANN — greedy neighbour hops, ~exact at a fraction of cost.

## Q153. Ragas four?
**Answer:** Faithfulness (supported by context), Answer Relevancy (answers the question), Context Precision (retrieved chunks relevant), Context Recall (needed context retrieved).

## Q154. Retrieval vs generation failure — mnemonic?
**Answer:** Low Recall → retrieval missed it. High Recall + Low Faithfulness → generator ignored it.

## Q155. RAG vs fine-tuning?
**Answer:** RAG = fresh knowledge in documents (+citations). Fine-tuning = behaviour in weights. Often both.

## Q156. HyDE?
**Answer:** Embed a hypothetical LLM-written answer to retrieve real docs.

## Q157. ReAct?
**Answer:** Thought → Action (tool) → Observation → repeat.

## Q158. Function calling — who executes?
**Answer:** Runtime code. The model only proposes name+arguments as JSON.

## Q159. Reflexion?
**Answer:** Verbal lesson from failure → memory → retry. No retraining.

## Q160. MCP one-liner?
**Answer:** One client per server; servers expose Tools (model), Resources (app), Prompts (user).

## Q161. Workflow vs agent?
**Answer:** Workflow = code-defined path. Agent = LLM decides the path dynamically.

## Q162. Agentic RAG loop?
**Answer:** Retrieve → grade docs (rewrite query if bad) → generate → grade hallucination/usefulness → regenerate.

## Q163. OWASP LLM01–10?
**Answer:** Injection, Sensitive Disclosure, Supply Chain, Poisoning, Improper Output Handling, Excessive Agency, System Prompt Leakage, Vector/Embedding Weaknesses, Misinformation, Unbounded Consumption.

## Q164. Direct vs indirect injection?
**Answer:** Direct = user types it. Indirect = planted in doc/web/RAG data the model reads later.

## Q165. NIST AI RMF?
**Answer:** Govern → Map → Measure → Manage.

## Q166. garak?
**Answer:** LLM vulnerability scanner — probes for injection/leakage/hallucination pre-release.

## Q167. Your project's 30-second pitch?
**Answer:** LangGraph parse→identify→plan→execute→format→human-review over a 6-tool read-only MCP server; Pydantic `AnalystAnswer` refuses to exist without lineage; role checks run before execution and again server-side; no write is even representable; every decision audit-logged.

## Q168. Three guardrails of your project?
**Answer:** Access scope (deny whole plan pre-execution), no mutation (Literal["read"] + no write tool + verb refusal), mandatory lineage (validator + re-check). Plus audit log.

## Q169. Why is keyword-brain honest design, not a shortcut?
**Answer:** Offline determinism + full traceability for the demo; LLM swaps into the parse node only, rest of architecture unchanged.

## Q170. Final viva rule?
**Answer:** Define → mechanism → example/limitation. Admit limits before the examiner finds them, and always name the extension path.
