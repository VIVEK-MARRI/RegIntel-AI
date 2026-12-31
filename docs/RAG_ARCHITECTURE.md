# RAG Architecture

The canonical production query flow is:

`query validation -> query understanding -> dense/BM25 retrieval -> RRF fusion -> reranking -> evidence validation -> context generation -> citation validation -> response policy`

The canonical user-facing entry point is `POST /api/v1/intelligence/query`. It uses the existing hybrid rerank pipeline, answer generator, citation service, confidence scorer, hallucination guard, governance service, and audit trail.

Tenant organization and historical `as_of_date` filters are passed through the intelligence pipeline into dense and hybrid retrieval. Invalid source filters are reported and do not broaden to the whole corpus.
