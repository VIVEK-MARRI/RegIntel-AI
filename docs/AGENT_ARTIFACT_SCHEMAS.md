# Agent Artifact Schemas

Typed artifacts include `AgentArtifact`, `VerificationFinding`, `VerificationAgentResult`, research findings, compliance obligations/gaps/actions, and risk assessments.

Artifacts preserve workflow ID, task ID, agent identity, organization ID, evidence IDs, citations, assumptions, warnings, confidence, and creation time. Malformed artifacts are rejected by Pydantic `extra="forbid"` schemas.
