# Module II — Retrieval-Augmented Generation (Sessions 7–16, CO2 + CO5) ★ HEAVIEST

## 1. What RAG is (S7) — Lewis et al. 2020
LLM parametric memory (weights) is stale + hallucination-prone. RAG adds **non-parametric memory**: retrieve relevant documents at query time, pass them as context, generate grounded in them.
**Two-stage pipeline:**
```
OFFLINE (index):  Documents → Chunk → Embed each chunk → Vector DB
ONLINE (query):   Question → Embed → Retrieve top-k chunks → Prompt = Q + chunks (+citations)
                  → LLM generates answer grounded in chunks
```
**Naive RAG:** load→split→embed→retrieve→generate (one pass, no fixes).
**Advanced RAG:** adds query rewriting/HyDE, hybrid search, reranking, iterative/agentic loops, evaluation (S13).

## 2. Ingestion & Chunking (S8) ★ exam comparison
LangChain tutorial default: **RecursiveTextSplitter, 1000 chars, 200 overlap.**

| Chunk size | Pros | Cons |
|---|---|---|
| **Small** (200–400) | Precise embedding match, less noise, cheap context | Answer split across chunks → lost context, retrieval fragments |
| **Large** (1500+) | Complete context, fewer fragments | Embedding diluted by irrelevant text, wastes context window, higher cost/latency |
| **Overlap ↑** (e.g. 20%) | Boundary info not lost | Duplication, more storage, near-duplicate chunks crowd top-k |
| **Overlap 0** | Clean, cheap | Sentence/answer cut at boundary → missed |

Strategies: fixed-size (simple, breaks meaning), recursive (split on \n\n→\n→sentence→word, respects structure — default), semantic (split where embedding shifts), structural/markdown/page-aware, parent-child (embed small child, retrieve parent big chunk).

## 3. Embeddings & Vector Databases (S9)
- Embedding model must be **same** for indexing and querying. Store vectors + metadata (source, page, ACL/permissions) in vector DB (Chroma, FAISS, Milvus, Pinecone).
- Exact search over millions of vectors too slow → **ANN (Approximate Nearest Neighbour)** e.g. **HNSW**: layered navigable small-world graph; greedily hops to closer neighbours — very fast, ~99% accurate, small recall loss. Others: IVF (cluster), PQ (compress).

## 4. Retrieval modes (S10) ★ exam comparison
| Mode | How | Wins when | Fails when |
|---|---|---|---|
| **Dense** | Embedding cosine similarity | Paraphrase, synonyms, meaning | Exact IDs, codes, rare keywords/acronyms |
| **Sparse** (BM25/TF-IDF) | Keyword frequency | Exact terms, product codes, names | Synonyms/paraphrase |
| **Hybrid** | Dense + Sparse, fused (e.g. Reciprocal Rank Fusion) | Both above (default best) | Needs score tuning |
| **+ Reranking** | Cross-encoder scores (query,chunk) **pairs** jointly on top-k from hybrid | Final precision | Slower/costlier — only rerank top 20→5 |

Bi-encoder (embedding both sides separately = fast, used for retrieval) vs Cross-encoder (sees both together = accurate, used for reranking).

## 5. Orchestration & Citations (S12)
Prompt assembly: system instruction ("Answer ONLY from context; if absent say I don't know; cite sources") + retrieved chunks (ordered by score) + question. Citations make answers verifiable and expose bad retrieval.

## 6. Evaluation — Ragas (S11) ★★★ CO5 diagnostic skill
| Metric | Question it answers | Low score means |
|---|---|---|
| **Faithfulness** | Are answer claims supported by retrieved context? | Generation hallucinated / ignored context |
| **Answer Relevancy** | Does answer address the question? | Off-topic, incomplete, or over-verbose |
| **Context Precision** | Of retrieved chunks, how many were relevant (and highly ranked)? | Retrieval returned noise — rerank/filter, reduce k |
| **Context Recall** | Of needed context, how much was retrieved? (vs ground-truth answer) | Retrieval missed the evidence — chunking/embedding/query problem |

**CO5 DIAGNOSIS TABLE — memorize:**
| Pattern | Failed stage | Fix |
|---|---|---|
| Low Recall, Low Faithfulness | **Retrieval** missed evidence | Better chunking, hybrid search, query rewrite/HyDE, larger k |
| High Recall, Low Faithfulness | **Generation** hallucinated despite evidence present | Stricter prompt "only from context", citations, smaller temp |
| Low Precision, ok Recall | Retrieval noisy | Reranker, threshold, smaller chunks/k |
| Faithful but Low Relevancy | Generation answered wrong/off-topic | Prompt/question handling, answer length |

## 7. Advanced RAG overview (S13)
- **HyDE:** LLM invents a hypothetical answer document → embed that → retrieve real docs similar to it. Helps short/vague questions.
- **GraphRAG:** extract entities+relations into knowledge graph, community summaries → answers multi-hop/global questions ("summarise themes across all docs") that chunk retrieval can't.
- Also: multi-query, query decomposition, corrective/agentic RAG (Module III).

## 8. RAG vs Fine-tuning (S14) ★ exam comparison
| | RAG | Fine-tuning (incl. LoRA) |
|---|---|---|
| Changes | External documents (no weight change) | Model weights/behaviour |
| Best for | Fresh/private/changing knowledge, citations, factual grounding | Format, style, tone, task skill, terminology behaviour |
| Update cost | Re-index docs (cheap) | Retrain (costly) |
| Risk | Bad retrieval → bad answer | Stale knowledge, catastrophic forgetting, memorised sensitive data |
| Combine | **Often both:** fine-tune for style + RAG for knowledge | |
Privacy: fine-tuned data can be memorised/leaked; RAG must enforce per-document access filters (metadata ACL) so users only retrieve what they're allowed to see. (OWASP LLM02/LLM08.)

## Must be able to explain (CO2/CO5 checklist)
☐ Index→Retrieve→Generate flow ☐ Chunk size/overlap trade-off ☐ Dense/sparse/hybrid/rerank choice ☐ HNSW in 2 lines ☐ 4 Ragas metrics ☐ Diagnose retrieval vs generation from scores ☐ RAG vs FT vs both
