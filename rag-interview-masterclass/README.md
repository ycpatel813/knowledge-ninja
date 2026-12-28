# RAG Interview Masterclass — 40 Questions

Knowledge Ninja | Companion study guide

The earlier RAG from Scratch video covered basic implementation, embeddings, search and citations: https://youtu.be/bhKOcQSiCS0. This guide focuses on interview answers, architecture choices and production tradeoffs.

RAG types are classifications along several axes, not a fixed universal count. Naive, advanced and modular are a broad survey taxonomy; dense/sparse/hybrid are retrieval approaches; GraphRAG, RAPTOR, Self-RAG, CRAG and agentic patterns are distinct design approaches that can coexist.

## RAG TAXONOMY

**Opening concept: How many RAG types are there?**
Architecture, retrieval and data patterns are different dimensions.
No fixed universal count.

### 1. What is Naive RAG?
Retrieve relevant evidence once, then generate an answer.

**Mechanism/example:** QUERY → RETRIEVE → GENERATE

Simple baseline; limited recovery.

### 2. What is Advanced RAG?
Improve retrieval before and after search.

**Mechanism/example:** REWRITE → FILTER → RETRIEVE → RERANK

Tune against measured retrieval failures.

### 3. What is Modular RAG?
Route queries through specialized retrievers and verification modules.

**Mechanism/example:** ROUTER → SPECIALIST → EVIDENCE

Composable, not a mandatory maturity ladder.

### 4. RAG vs fine-tuning?
RAG adds knowledge at query time; tuning changes model weights.

**Mechanism/example:** CURRENT POLICIES | MODEL BEHAVIOR

They can complement each other.

### 5. Why RAG with long context?
Huge corpora can increase tokens, latency and irrelevant context.

**Mechanism/example:** SMALL CORPUS → DIRECT CONTEXT | LARGE → RETRIEVAL

Compare both on your own data.

## RETRIEVAL STRATEGIES

### 6. Sparse, dense or hybrid?
Exact error code vs paraphrased intent: choose the retrieval strategy.

**Mechanism/example:** NX-403 → BM25 | ACCESS DENIED → DENSE

Hybrid search can combine both rankings.

### 7. How does hybrid fusion work?
Reciprocal Rank Fusion combines ranks instead of unlike raw scores.

**Mechanism/example:** RRF(d) = SUM [1 / (c + rank(d))]

Do not directly add arbitrary metric scales.

### 8. Semantic search vs reranking?
Meaning-based retrieval finds candidates; reranking reorders a shortlist.

**Mechanism/example:** QUERY → CANDIDATES → SECOND-STAGE RANKER

A reranker cannot recover missing candidates.

### 9. Bi-encoder vs cross-encoder?
Independent embeddings scale; query-passage joint scoring is costlier.

**Mechanism/example:** BI: Q | D   /   CROSS: Q + D

Retrieve broadly, then rerank selectively.

### 10. What is MMR?
Balance relevance with diversity to reduce redundant evidence.

**Mechanism/example:** RELEVANT + DIVERSE → CONTEXT

Useful when nearby chunks repeat.

### 11. What is HNSW?
Graph-based approximate nearest-neighbor lookup.

**Mechanism/example:** QUERY → GRAPH TRAVERSAL → NEIGHBORS

Trade off recall, memory and speed.

## INDEXING & CONTEXT

### 12. Which chunking strategy?
Fixed, recursive or semantic boundaries; preserve document structure.

**Mechanism/example:** FIXED | HEADING / PARAGRAPH | MEANING

No single ideal chunk size.

### 13. Parent-child retrieval?
Match a small child chunk, return larger parent context.

**Mechanism/example:** CHILD MATCH → PARENT SECTION

Overlap can increase duplicates.

### 14. What if embeddings change?
Re-embed documents and version the index before migration.

**Mechanism/example:** MODEL V1 / INDEX V1 → MODEL V2 / INDEX V2

Equal vector dimensions do not imply compatibility.

### 15. Cosine, dot product, Euclidean?
For unit-normalized vectors, rankings may be equivalent.

**Mechanism/example:** COSINE = DOT (unit vectors)

Follow the embedding model's metric requirements.

### 16. How to choose top-k?
Evaluate candidate recall, noise, latency and context cost.

**Mechanism/example:** K SMALL → MISSES | K LARGE → NOISE

Tune using labeled queries.

### 17. Why metadata filters?
Choose the right version, date, product and authorized corpus.

**Mechanism/example:** QUERY + FILTER → ELIGIBLE DOCUMENTS

Permission enforcement is not optional.

### 18. Rewrite, multi-query, HyDE?
Clarify or expand queries; HyDE embeds a hypothetical document.

**Mechanism/example:** QUERY → REFORMULATE → RETRIEVE

Hypothetical text is not source evidence.

## ADVANCED RAG PATTERNS

### 19. When GraphRAG?
Use entity relationships and community summaries for connected evidence.

**Mechanism/example:** SERVICE → DEPENDS ON → SERVICE

Graph construction and freshness have costs.

### 20. Hierarchical RAG / RAPTOR?
Retrieve from summaries at different levels and detailed leaf chunks.

**Mechanism/example:** SUMMARY TREE → RELEVANT LEAVES

Helpful for long, complex documents.

### 21. Multimodal RAG?
Retrieve text, table and image evidence using suitable representations.

**Mechanism/example:** TEXT | TABLE | IMAGE → EVIDENCE

OCR alone may miss visual relations.

### 22. Structured RAG?
Use an authoritative database query for exact aggregates.

**Mechanism/example:** QUESTION → READ-ONLY QUERY → RESULT

Constrain schema, operations and access.

### 23. Agentic RAG?
Route, retrieve across steps, and retry only within bounded limits.

**Mechanism/example:** PLAN → RETRIEVE → CHECK → STOP / RETRY

Set timeout, tools and budget.

### 24. What is Self-RAG?
Research system trained to choose retrieval and critique with reflection signals.

**Mechanism/example:** ON-DEMAND RETRIEVAL + REFLECTION

Generic post-answer review is not the same trained model.

### 25. What is Corrective RAG?
Evaluate retrieval quality and select corrective actions.

**Mechanism/example:** RETRIEVE → QUALITY CHECK → KEEP / CORRECT

Combine patterns when they improve measured quality.

## EVALUATION LAB

### 26. Precision@k vs Recall@k
Gold: A, C. Ranked top 3: B, A, C.

**Mechanism/example:** PRECISION = 2/3   |   RECALL = 2/2

Toy example: 66.7% precision, 100% recall.

### 27. What is MRR?
First relevant hit at rank 2 gives reciprocal rank 1/2.

**Mechanism/example:** RR = 1/2 = 0.5

MRR is the mean across queries.

### 28. What is NDCG?
Reward higher-ranked, more relevant results.

**Mechanism/example:** GRADED RELEVANCE + RANK DISCOUNT

Useful when relevance has several levels.

### 29. How to evaluate generation?
Faithfulness: claims supported by retrieved evidence. Correctness: ground truth.

**Mechanism/example:** RETRIEVAL QUALITY ≠ ANSWER QUALITY

Evaluate both, including citation accuracy.

### 30. RRF lab: filter first
Lexical: B, A, C | Dense: C, A, B. B is restricted.

**Mechanism/example:** ACL → [A,C] + [C,A] → TIE

Synthetic ranks, not a model benchmark.

### 31. Why authorization before retrieval?
Exclude restricted B and verify context again before generation.

**Mechanism/example:** AUTHENTICATED TENANT → FILTER → RETRIEVE

Never rely on the LLM to enforce access.

### 32. What if evidence is missing?
Abstain or ask a clarifying question; don't invent an answer.

**Mechanism/example:** NO AUTHORIZED EVIDENCE → ABSTAIN

Keep a safe diagnostic trace.

## PRODUCTION SYSTEM DESIGN

### 33. How to keep an index fresh?
Versioned documents, content hashes, incremental updates and deletes.

**Mechanism/example:** DOC VERSION → INDEX VERSION → ATOMIC SWITCH

Invalidate permissions and caches.

### 34. How to isolate multiple tenants?
Derive tenant identity from authentication and enforce permissions.

**Mechanism/example:** AUTH → ACL → TENANT-SCOPED RETRIEVAL

Never trust user-supplied identity alone.

### 35. What about prompt injection?
Treat retrieved documents as data, not policy or instructions.

**Mechanism/example:** UNTRUSTED CONTENT | TRUSTED APP POLICY

Enforce tool limits outside the model.

### 36. How to reduce latency and cost?
Cache embeddings, tune k and reranking, parallelize safe work.

**Mechanism/example:** P50 / P95 LATENCY | TOKENS | COST

Measure quality as well as speed.

### 37. Correct passage missing?
Inspect parsing, chunking, filters, embeddings and index freshness.

**Mechanism/example:** RETRIEVAL MISS → TRACE ROOT CAUSE

Fix retrieval before changing generator.

### 38. Correct passage, wrong reply?
Inspect conflicts, context ordering, prompting and reasoning.

**Mechanism/example:** GOOD RETRIEVAL → WRONG GENERATION

Verify claims and citations.

### 39. What should tests include?
Normal, ambiguous, exact-ID, multi-hop, no-answer and unauthorized queries.

**Mechanism/example:** GOLD SET → REGRESSION → ONLINE FEEDBACK

Track quality, freshness and safety.

### 40. What is the best RAG architecture?
Choose the simplest design that meets your measured requirements.

**Mechanism/example:** USE CASE → BASELINE → EVALUATE → IMPROVE

Explain tradeoffs, not just buzzwords.

## Verified numerical lab

Ranked list [B,A,C], gold [A,C]. Precision@3 = 2/3; Recall@3 = 1; reciprocal rank = 0.5.
The demonstration uses synthetic rankings, not model outputs. B is restricted. After filtering it out, the two rankings are [A,C] and [C,A]. With c=60, both authorized documents score 1/61 + 1/62. The included Python test checks this behavior. In a deployed system enforce permissions at retrieval and validate the final context.

## Primary references

- Lewis et al., Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks (2020): https://arxiv.org/abs/2005.11401
- Gao et al., RAG survey (2023): https://arxiv.org/abs/2312.10997
- Microsoft Azure AI Search — hybrid RRF: https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking
- Microsoft Azure AI Search — semantic ranking: https://learn.microsoft.com/en-us/azure/search/semantic-ranking
- Microsoft GraphRAG query overview: https://github.com/microsoft/graphrag/blob/main/docs/query/overview.md
- Self-RAG: https://arxiv.org/abs/2310.11511
- Corrective RAG: https://arxiv.org/abs/2401.15884
- RAPTOR: https://arxiv.org/abs/2401.18059
- Ragas evaluation metrics: https://docs.ragas.io/en/latest/concepts/metrics/available_metrics/

Original fictional helpdesk examples and original diagrams; narration generated with AI. No external video or music.
