# Agent Architecture

The implementation uses the existing intelligence agent framework:

- Research Agent retrieves regulatory evidence through the canonical RAG-backed research provider.
- Compliance Agent consumes structured research and existing compliance services.
- Risk Agent consumes complete compliance findings and existing forecasting/impact services.
- Verification Agent independently validates evidence and citations.
- CoordinatorDriver selects a simple research workflow or a full regulatory assessment.

All agents exchange Pydantic-validated schemas and preserve organization context.
