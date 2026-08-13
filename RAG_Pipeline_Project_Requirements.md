# Project Requirements — Multimodal RAG Pipeline (Intermediate Level)

**Prepared by:** Client
**For:** Developer / Implementation Owner
**Project Type:** Intermediate — Retrieval-Augmented Generation (RAG) system with multimodal ingestion

---

## 1. Project Overview

I need a Retrieval-Augmented Generation (RAG) system built from the ground up, then progressively upgraded through chunking, retrieval, evaluation, and one advanced architecture layer. The system must go beyond plain text — it needs to ingest and answer questions over **text, PDFs, Word docs, Wikipedia articles, images, and videos**.

I don't want every possible technique from every phase implemented — that's over-engineering for an intermediate project. Where a phase offers multiple equivalent options (e.g., 3 chunking strategies, 3 advanced architectures), **pick the single best-fit option and implement that one well**, rather than all of them shallowly.

I am not asking you to plan *how* you'll build it (sequencing, daily schedule, etc.) — that's on me. I just need the **what**: a clear spec of what the final system must contain.

---

## 2. Core Requirement: Multimodality

This is non-negotiable — the system must handle a heterogeneous knowledge base, not just `.txt` files.

| Input Type | Requirement |
|---|---|
| Plain text | Direct ingestion and chunking |
| Wikipedia articles | Fetch via API or scrape, strip markup, treat as text source |
| PDF | Extract text (and where possible, embedded images/tables) |
| Word (.docx) | Extract text, headings, and structure |
| Images | Generate captions/embeddings (e.g., CLIP) so images become retrievable and can support image-grounded answers |
| Video | Extract audio → transcript (e.g., Whisper) + optionally keyframes → treat transcript as the primary retrievable text source |

**Requirement:** All modalities must land in the **same vector store** with metadata identifying `source_type` (pdf/docx/image/video/wiki/text), so a single query can retrieve across all of them. Cross-modal retrieval (e.g., a text query returning a relevant image) is a stretch goal, not mandatory — but the metadata schema must support it.

---

## 3. Functional Requirements by Phase

### Phase 1 — Foundation (Required, full build)
A minimal RAG pipeline built without heavy frameworks, to prove the core loop works:
- Load a document
- Chunk it (fixed-size, simple)
- Embed with a lightweight model (`all-MiniLM-L6-v2` or similar)
- Store vectors (dict or FAISS)
- Retrieve via cosine similarity
- Answer using a local/hosted LLM

**Deliverable:** One working script/notebook proving ingestion → retrieval → generation end to end.

---

### Phase 2 — Chunking (Pick ONE strategy)
Do **not** implement fixed-size, semantic, and proposition chunking all three.

**My choice: Semantic Chunking.**
Reason: it's the best middle ground for an intermediate project — smarter than fixed-size (which will cut sentences/context awkwardly across PDFs and Wikipedia text), and far less complex/costly than proposition chunking (which requires an LLM call per proposition and is overkill here, especially with video transcripts in the mix).

**Requirement:**
- Chunk boundaries determined by embedding similarity between sentences, not arbitrary token counts.
- Chunk size should be tunable within a sensible range (e.g., 200–500 tokens) as a fallback ceiling.
- Include chunk headers (short summary/title per chunk) since content is coming from multiple document types — this is essential for traceability (a user should be able to tell "this chunk came from the PDF, page 4" vs "this chunk came from a video transcript at 3:40").

**Skip:** Contextual compression, proposition chunking, chunking showdown comparison — not needed for an intermediate deliverable.

---

### Phase 3 — Query Enhancement & Retrieval (Pick a focused subset)
Implementing every technique here (HyDE, HyPE, fusion, reranking, dartboard, hierarchical indices, 3 vector DBs) is too much. I want a **hybrid retrieval pipeline**, not a technique showcase.

**My choices:**
1. **Query rewriting** (simple query transformation) — clean up/expand user queries before retrieval.
2. **Hybrid search** — BM25 (keyword) + dense vector retrieval, combined via Reciprocal Rank Fusion (RRF).
3. **Reranking** — take top-20 hybrid results, rerank to top-5 using a cross-encoder.
4. **Vector store: Chroma** (over FAISS/Qdrant) — I want metadata filtering (by `source_type`, date, etc.) which Chroma handles natively and simply.

**Skip:** HyDE, HyPE, dartboard/explainable retrieval, hierarchical indices, FAISS/Qdrant — not required. I don't need three vector DBs evaluated; Chroma is the final decision.

**Requirement:** The retrieval pipeline must support filtering by modality (e.g., "only search PDFs" or "only search video transcripts") using metadata, on top of hybrid search + reranking.

---

### Phase 4 — Evaluation (Required, full build — this is my priority)
This is the phase I care most about getting right, since "intermediate project" still needs to prove the system actually works, not just run.

**Requirements:**
- Build a **RAGAS-based evaluation pipeline**.
- Create a golden set of **20 question–answer pairs**, deliberately spread across modalities (some answerable only from PDF, some only from the video transcript, some from Wikipedia text, etc.) — this is how I'll prove multimodality actually works, not just ingestion.
- Compute at minimum:
  - **Faithfulness**
  - **Answer relevancy**
  - **Context precision**
  - **Context recall**
- Log all results to a CSV, and flag any question scoring **< 0.7** on any metric.
- Optional (nice-to-have, not required): hallucination detection via DeepEval.

**Deliverable:** A reusable `evaluate.py` (or notebook) that can be pointed at any version of the pipeline and produce a scored CSV report.

---

### Phase 5 — Advanced Architecture (Pick ONE)
Do not build RAPTOR, GraphRAG, Self-RAG, CRAG, and MemoRAG all together — pick one architectural upgrade.

**My choice: Self-RAG / CRAG (adaptive & corrective retrieval).**
Reason: Given the multimodal, mixed-quality source mix (video transcripts are noisier than PDFs, Wikipedia is clean), the system needs to know **when retrieval failed or was low-confidence and self-correct** (e.g., re-query, fall back to a different modality, or say "I don't have enough context") rather than confidently hallucinating an answer. This directly complements the Phase 4 evaluation goal — I can literally watch the flagged low-score questions from RAGAS get fixed by this layer.

**Requirement:**
- After initial retrieval, the system scores retrieval quality/confidence.
- If confidence is low, trigger a corrective action: query reformulation, retrieval from an alternate modality/source, or explicit "insufficient context" response instead of a hallucinated answer.

**Skip:** RAPTOR, GraphRAG (Microsoft or LangChain version), MemoRAG, multi-modal fusion architecture as a separate module — image/video are already handled at the ingestion layer per Section 2, so a dedicated "multimodal RAG architecture" on top is redundant for this scope.

---

## 4. Non-Functional Requirements

- **Traceability:** Every answer must cite which source(s) and modality it came from (file name, page number, video timestamp, etc.).
- **Extensibility:** Adding a new document/image/video later should not require re-architecting ingestion — just re-running the same pipeline.
- **Reproducibility:** Evaluation results must be re-runnable and comparable across pipeline versions (baseline vs. hybrid+reranking vs. Self-RAG).
- **No production infra required** — local/dev-scale is fine (no need for distributed serving, auth, etc.).

---

## 5. Final Tech Stack (Decisions Made — No Need to Re-Debate)

| Component | Choice |
|---|---|
| Embedding model (text) | `all-MiniLM-L6-v2` (or similar lightweight sentence-transformer) |
| Embedding model (images) | CLIP |
| Video → text | Whisper (audio transcription) |
| PDF/DOCX parsing | Any standard extractor (e.g., PyMuPDF / python-docx) |
| Chunking | Semantic chunking + chunk headers |
| Vector store | Chroma |
| Retrieval | BM25 + dense, fused via RRF, then cross-encoder reranking |
| Query handling | Basic query rewriting |
| Advanced layer | Self-RAG / CRAG (adaptive, corrective retrieval) |
| Evaluation | RAGAS (faithfulness, relevancy, context precision/recall) + CSV logging |
| Framework | LangChain or LlamaIndex — developer's choice, just be consistent throughout |

---

## 6. Deliverables Checklist

- [ ] Phase 1: working minimal RAG script/notebook
- [ ] Multimodal ingestion module (text, Wikipedia, PDF, DOCX, image, video) → unified vector store with `source_type` metadata
- [ ] Semantic chunking with chunk headers
- [ ] Hybrid retrieval (BM25 + dense + RRF) + reranking, with metadata filtering by modality
- [ ] RAGAS evaluation pipeline with 20-question multimodal golden set + CSV report with <0.7 flags
- [ ] Self-RAG/CRAG corrective layer, demonstrably improving previously-flagged low-score answers
- [ ] Short written summary (1 page) of before/after evaluation scores once the corrective layer is added

## 7. Success Criteria

The project is considered complete when:
1. A single query can retrieve relevant content regardless of source modality.
2. RAGAS scores are logged for all 20 golden questions.
3. At least one question that initially scored < 0.7 shows measurable improvement after the Self-RAG/CRAG layer is added.
