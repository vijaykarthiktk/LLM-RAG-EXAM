# Module I — LLM Foundations & Prompt Engineering (Sessions 1–6, CO1)

## 1. Generative AI / NLP → LLMs (S1)
- **NLP (classic):** rule/task-specific models (classification, translation) — one model, one task.
- **LLM:** pre-trained on massive text with ONE objective (next-token prediction), then adapted to many tasks via prompting/fine-tuning.
- **Limits (exam favourite):** hallucination (confident falsehood), bias from training data, knowledge cutoff, finite context window, no guaranteed reasoning/arithmetic, memorisation→privacy leakage, latency/cost at scale.

## 2. Transformer (S2) — "Attention Is All You Need" (2017)
Key idea: process all tokens **in parallel**, letting each token attend to others. No recurrence (unlike RNN/LSTM) → faster training, long-range dependencies.

**Scaled dot-product self-attention:**
```
Attention(Q,K,V) = softmax( QKᵀ / √dₖ ) · V
Q = queries (what I'm looking for), K = keys (what I offer), V = values (what I pass on)
```
- ÷√dₖ stops dot-products exploding → softmax stays trainable.
- **Multi-head attention:** several QKV sets in parallel → captures different relations (syntax, coreference, position).
- **Positional encoding** (sinusoidal / learned / RoPE): attention alone has no order — must inject position.
- Each block: Multi-Head Attention → Add&Norm (residual) → Feed-Forward → Add&Norm.
- **Encoder-only** (BERT): understanding/embeddings. **Decoder-only** (GPT/LLaMA): generation, causal mask (can't see future tokens). **Encoder-decoder** (T5): translation/summarisation.

## 3. Tokenization & Embeddings (S2)
- Text → **tokens** (subwords, BPE / WordPiece / SentencePiece) → token IDs → **embeddings** (vectors) + positional → contextual representations.
- BPE: start with characters, iteratively merge most frequent pairs. Rare words split into pieces → no unknown-word problem, but token count ≠ word count (code/URLs/non-English cost more).
- **Static embedding** (word2vec): one vector per word. **Contextual** (transformer): vector depends on sentence — "bank" differs for river vs money.
- Similarity = **cosine similarity** (angle, direction = meaning): `cos = (A·B)/(‖A‖‖B‖)`. Similar meaning → close vectors. This is the foundation of RAG retrieval.

## 4. Training Lifecycle, RLHF, LoRA (S3)
| Stage | What | Data | Objective |
|---|---|---|---|
| **Pre-training** | Learn language/world knowledge | Huge raw web/books/code | Next-token prediction (cross-entropy loss) |
| **SFT** (instruction tuning) | Follow instructions, chat format | Curated instruction→response pairs | Supervised loss on responses |
| **RLHF** | Align with human preference (helpful, harmless) | Human rankings of outputs | Maximise reward model score |
| **Fine-tuning/LoRA** | Adapt to a domain/task | Smaller task dataset | Task loss |

**RLHF pipeline (3 steps):** 1) SFT model → 2) Train **reward model** on human rankings (which answer is better?) → 3) **PPO**: policy updated to maximise reward (−KL penalty so it doesn't drift into gibberish that games the reward).
**LoRA (Low-Rank Adaptation):** freeze base weights W; learn only ΔW = B·A where A,B are tiny rank-r matrices (r≪d). Train A,B only → merge at inference (W+ΔW). **Benefits:** few trainable params, cheap, no catastrophic forgetting of base, easy to swap adapters. QLoRA = LoRA on a quantised (4-bit) frozen base.

## 5. APIs, Open Models, Sampling (S4)
- **Inference:** autoregressively generate one token at a time using predicted probabilities; KV-cache stores past K/V for speed. Open models (LLaMA/Mistral via Ollama/HF) vs API models (control, cost, privacy).
- **Sampling controls the dice:**
  - **Greedy** (temp=0): always argmax — deterministic, repetitive. Best for factual/extraction.
  - **Temperature:** scales logits before softmax. <1 sharper/safer, >1 flatter/more random/creative.
  - **Top-k:** sample only among k most probable tokens.
  - **Top-p (nucleus):** sample among smallest set whose cumulative prob ≥ p (e.g. 0.9).
  - Repetition penalty, max_tokens, context window length also matter.
- Exam line: *"Same prompt + different temperature/top-p = different output distribution; temperature does not add knowledge, it changes randomness."*

## 6. Prompt Engineering (S5)
- Anatomy: **system** (role/rules) + **user** (task) + assistant history. Add: clear instruction, delimiters `<data>...</data>`, few-shot examples, required output format, constraints ("answer only from context", "say I don't know").
- **Zero-shot** (instruction only) vs **few-shot** (examples in prompt). **Chain-of-Thought:** "think step by step" improves multi-step reasoning. **P-tuning:** learned soft-prompt vectors prepended (trained, not hand-written) — contrast with hand-written prompts.
- Prompting ≠ fine-tuning: prompting changes input at inference, no weight change; fine-tuning changes weights.

## Must be able to explain (CO1 checklist)
☐ Transformer QKV + multi-head + positional + causal mask  ☐ Token→embedding→attention flow  ☐ Pretrain/SFT/RLHF stages  ☐ LoRA ΔW=BA  ☐ Temperature/top-k/top-p effects  ☐ Few-shot & CoT
