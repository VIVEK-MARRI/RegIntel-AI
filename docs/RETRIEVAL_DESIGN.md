# Retrieval Design

The retrieval design combines pgvector or a configured fallback dense search with BM25 lexical search and Reciprocal Rank Fusion. RRF candidates are optionally reranked with the configured BGE cross-encoder.

Dense retrieval enforces:
- Organization ID
- Active/superseded document state
- Source and document filters
- Effective, expiry, and repeal date constraints for historical queries

A reranker failure is surfaced as `rerank_degraded`; the response must not be presented as fully reranked or fully verified.
