# Embedding Design

The configured BGE provider distinguishes query and document encoding, applies the configured query instruction, and supports batch encoding.

Production embedding ingestion uses:
- Configured model name
- Stored dimension
- Vector normalization
- Batch processing
- Dimension validation
- NaN/infinity rejection
- Per-batch retry and persistence status
- Async executor offloading for synchronous model inference

Empty text and malformed vectors are rejected rather than converted to fake zero embeddings.
