"""Hybrid + Rerank Pipeline Service.

End-to-end retrieval pipeline that chains:
  Query Understanding -> Dense Retrieval -> BM25 Retrieval ->
  RRF Fusion -> Cross-Encoder Reranking

This is the primary service for production search, providing the highest
retrieval quality by combining all retrieval and ranking stages.
"""

from __future__ import annotations

import logging
import time
import uuid
from datetime import date
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from app.models.document import SourceEnum
from app.schemas.hybrid import (
    FusionMethod,
    RetrievalStrategy,
)
from app.services.hybrid.service import HybridRetriever

logger = logging.getLogger(__name__)


@dataclass
class HybridRerankTelemetry:
    """Full-pipeline telemetry for a hybrid retrieval + reranking operation."""

    # Query analysis
    query: str = ""
    query_type: str = "unknown"
    query_confidence: float = 0.0
    recommended_strategy: str = "hybrid"

    # Retrieval
    dense_latency_ms: float = 0.0
    bm25_latency_ms: float = 0.0
    fusion_latency_ms: float = 0.0
    dense_count: int = 0
    bm25_count: int = 0
    fused_count: int = 0
    overlap_count: int = 0
    overlap_pct: float = 0.0

    # Reranking
    rerank_latency_ms: float = 0.0
    rerank_candidates: int = 0
    rerank_results: int = 0
    rerank_model: str = ""
    rerank_degraded: bool = False

    # Overall
    total_latency_ms: float = 0.0
    results_returned: int = 0

    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "query": self.query,
            "query_type": self.query_type,
            "query_confidence": self.query_confidence,
            "recommended_strategy": self.recommended_strategy,
            "dense_latency_ms": self.dense_latency_ms,
            "bm25_latency_ms": self.bm25_latency_ms,
            "fusion_latency_ms": self.fusion_latency_ms,
            "dense_count": self.dense_count,
            "bm25_count": self.bm25_count,
            "fused_count": self.fused_count,
            "overlap_count": self.overlap_count,
            "overlap_pct": self.overlap_pct,
        "rerank_latency_ms": self.rerank_latency_ms,
        "rerank_candidates": self.rerank_candidates,
        "rerank_results": self.rerank_results,
        "rerank_model": self.rerank_model,
        # True when the cross-encoder was unavailable and fusion order was
        # used instead. Surfaced explicitly — never a silent downgrade.
        "rerank_degraded": self.rerank_degraded,
            "total_latency_ms": self.total_latency_ms,
            "results_returned": self.results_returned,
        }


class HybridRerankPipeline:
    """End-to-end hybrid retrieval + reranking pipeline.

    Orchestrates the full retrieval flow:
    1. (optional) Query understanding via ``QueryAnalyzer``
    2. Concurrent dense + BM25 retrieval
    3. RRF fusion of candidate lists
    4. Cross-encoder reranking for precision

    Usage:
        pipeline = HybridRerankPipeline(hybrid_retriever, reranker_service)
        response = await pipeline.search("RBI KYC requirements", top_k=5)
    """

    def __init__(
        self,
        hybrid_retriever: HybridRetriever,
        reranker_service: "RerankerService",
    ):
        self.hybrid_retriever = hybrid_retriever
        self.reranker = reranker_service
        # Detect cross-encoder availability ONCE (package presence only —
        # never triggers a model download). When unavailable every request
        # uses the fusion-order fallback without retrying the load or
        # spamming the logs.
        try:
            import importlib.util

            self._rerank_available = (
                importlib.util.find_spec("sentence_transformers") is not None
            )
        except Exception:
            self._rerank_available = False
        if not self._rerank_available:
            logger.warning(
                "Cross-encoder unavailable (torch/sentence-transformers not "
                "installed): reranking disabled, RRF fusion order will be "
                "used and flagged as degraded."
            )

    async def search(
        self,
        query: str,
        top_k: int = 5,
        rerank_top_k: Optional[int] = None,
        rerank_score_threshold: float = 0.0,
        fusion_candidate_k: int = 20,
        dense_top_k: int = 20,
        bm25_top_k: int = 20,
        dense_weight: float = 0.5,
        bm25_weight: float = 0.5,
        fusion_method: FusionMethod = FusionMethod.RRF,
        rrf_k: int = 60,
        source: Optional[SourceEnum] = None,
        document_id: Optional[uuid.UUID] = None,
        use_query_analysis: bool = True,
        active_only: bool = True,
        organization_id: Optional[str] = None,
        as_of_date: Optional[date] = None,
    ) -> "HybridRerankResponse":
        """Execute the full hybrid retrieval + reranking pipeline.

        Args:
            query: User search query.
            top_k: Number of final results to return after reranking.
            rerank_top_k: Max candidates to pass to the reranker
                (defaults to ``fusion_candidate_k``).
            rerank_score_threshold: Minimum cross-encoder score to keep.
            fusion_candidate_k: Number of fused candidates before reranking.
            dense_top_k: Dense candidates to fetch per query.
            bm25_top_k: BM25 candidates to fetch per query.
            dense_weight: Dense fusion weight.
            bm25_weight: BM25 fusion weight.
            fusion_method: RRF or weighted_sum.
            rrf_k: RRF smoothing constant.
            source: Optional source filter (RBI/SEBI).
            document_id: Optional document filter.
            use_query_analysis: Whether to use QueryAnalyzer for strategy selection.
            active_only: Whether to retrieve only active (non-superseded) documents.

        Returns:
            HybridRerankResponse with reranked results and full telemetry.
        """
        start_total = time.perf_counter()
        telemetry = HybridRerankTelemetry(query=query)

        # ------------------------------------------------------------------
        # Stage 1: Hybrid retrieval (concurrent dense + BM25 + fusion)
        # ------------------------------------------------------------------
        hybrid_response = await self.hybrid_retriever.retrieve_hybrid(
            query=query,
            top_n=fusion_candidate_k,
            dense_top_k=dense_top_k,
            bm25_top_k=bm25_top_k,
            dense_weight=dense_weight,
            bm25_weight=bm25_weight,
            strategy=RetrievalStrategy.HYBRID,
            fusion_method=fusion_method,
            rrf_k=rrf_k,
            source=source,
            document_id=document_id,
            use_query_analysis=use_query_analysis,
            active_only=active_only,
            organization_id=organization_id,
            as_of_date=as_of_date,
        )

        # Extract telemetry from hybrid response metrics
        metrics = hybrid_response.metrics
        telemetry.query_type = metrics.get("query_type", "unknown")
        telemetry.query_confidence = metrics.get("query_confidence", 0.0)
        telemetry.recommended_strategy = metrics.get("recommended_strategy", "hybrid")
        telemetry.dense_latency_ms = metrics.get("dense_latency_ms", 0.0)
        telemetry.bm25_latency_ms = metrics.get("bm25_latency_ms", 0.0)
        telemetry.fusion_latency_ms = metrics.get("fusion_latency_ms", 0.0)
        telemetry.dense_count = metrics.get("dense_count", 0)
        telemetry.bm25_count = metrics.get("bm25_count", 0)
        telemetry.overlap_count = metrics.get("overlap_count", 0)
        telemetry.overlap_pct = metrics.get("overlap_percentage", 0.0)

        # ------------------------------------------------------------------
        # Stage 2: Cross-encoder reranking
        # ------------------------------------------------------------------
        candidates = [
            {
                "chunk_id": r.chunk_id,
                "content": r.content,
                "score": r.score,
                "metadata": r.metadata,
                "dense_score": r.dense_score,
                "bm25_score": r.bm25_score,
                "dense_rank": r.dense_rank,
                "bm25_rank": r.bm25_rank,
            }
            for r in hybrid_response.results
        ]

        effective_top_k = rerank_top_k if rerank_top_k is not None else top_k

        rerank_degraded = False
        if not self._rerank_available:
            rerank_response = self._fusion_order_fallback(
                candidates,
                top_k=effective_top_k,
                score_threshold=rerank_score_threshold,
            )
            rerank_degraded = True
        else:
            try:
                rerank_response = self.reranker.rerank(
                    query=query,
                    candidates=candidates,
                    top_k=effective_top_k,
                    score_threshold=rerank_score_threshold,
                )
            except Exception as exc:
                # Model failed at request time ( evicted, OOM, corrupt
                # weights): degrade once more rather than failing retrieval.
                # From here on this instance stops retrying the load.
                logger.warning(
                    "Cross-encoder rerank failed (%s); falling back to "
                    "fusion order for this and subsequent queries",
                    exc,
                )
                self._rerank_available = False
                rerank_response = self._fusion_order_fallback(
                    candidates,
                    top_k=effective_top_k,
                    score_threshold=rerank_score_threshold,
                )
                rerank_degraded = True

        telemetry.rerank_latency_ms = rerank_response.report.latency_ms
        telemetry.rerank_candidates = len(candidates)
        telemetry.rerank_results = len(rerank_response.results)
        telemetry.rerank_model = rerank_response.report.model_name
        telemetry.rerank_degraded = rerank_degraded

        # ------------------------------------------------------------------
        # Build final response
        # ------------------------------------------------------------------
        total_latency = (time.perf_counter() - start_total) * 1000.0
        telemetry.total_latency_ms = total_latency
        telemetry.fused_count = len(candidates)
        telemetry.results_returned = len(rerank_response.results)

        logger.info(
            "Hybrid+Rerank pipeline complete. Query='%s', Type=%s, "
            "Dense=%d, BM25=%d, Fused=%d, Reranked=%d, "
            "Total=%.2fms (retrieval=%.2fms, rerank=%.2fms).",
            query[:80],
            telemetry.query_type,
            telemetry.dense_count,
            telemetry.bm25_count,
            telemetry.fused_count,
            telemetry.results_returned,
            total_latency,
            total_latency - telemetry.rerank_latency_ms,
            telemetry.rerank_latency_ms,
        )

        rerank_report_dict = None
        if rerank_response.report:
            rerank_report_dict = rerank_response.report.model_dump()

        return HybridRerankResponse(
            query=query,
            results=rerank_response.results,
            rerank_report=rerank_report_dict,
            telemetry=telemetry.to_dict(),
            hybrid_metrics=metrics,
            rerank_degraded=rerank_degraded,
        )

    @staticmethod
    def _fusion_order_fallback(
        candidates: List[Dict[str, Any]],
        *,
        top_k: Optional[int],
        score_threshold: float,
    ):
        """Rank by RRF fusion score when the cross-encoder can't load.

        Returned in the same RerankResponse shape so every downstream
        consumer (intelligence pipeline, diagnostics) works unchanged.
        """
        from app.schemas.reranker import RerankReport, RerankResponse, RerankResult

        ordered = sorted(
            candidates,
            key=lambda c: (
                -float(c.get("score", 0.0) or 0.0),
                str(c.get("chunk_id", "")),
            ),
        )
        threshold = float(score_threshold or 0.0)
        kept = [c for c in ordered if float(c.get("score", 0.0) or 0.0) >= threshold]
        kept = kept[: max(1, int(top_k or 5))]
        results = [
            RerankResult(
                chunk_id=str(c.get("chunk_id", "")),
                rerank_score=float(c.get("score", 0.0) or 0.0),
                original_score=float(c.get("score", 0.0) or 0.0),
                original_rank=idx + 1,
                new_rank=idx + 1,
                content=c.get("content", "") or "",
                metadata=c.get("metadata", {}) or {},
            )
            for idx, c in enumerate(kept)
        ]
        return RerankResponse(
            query="",
            results=results,
            report=RerankReport(
                model_name="fusion-order-fallback",
                candidates_received=len(candidates),
                candidates_returned=len(results),
                candidates_filtered=len(ordered) - len(kept),
                score_threshold_applied=threshold,
                top_k_applied=int(top_k or 5),
            ),
        )


# ---------------------------------------------------------------------------
# Response schema (defined here to avoid circular imports)
# ---------------------------------------------------------------------------

from pydantic import BaseModel as PydanticBaseModel  # noqa: E402


class HybridRerankResponse(PydanticBaseModel):
    """Full response from the hybrid retrieval + reranking pipeline."""

    query: str
    results: List  # List[RerankResult]
    rerank_report: Optional[Dict[str, Any]] = None
    telemetry: Dict[str, Any] = {}
    hybrid_metrics: Dict[str, Any] = {}
    # True when the cross-encoder was unavailable and fusion order was used.
    rerank_degraded: bool = False
