# Agent Workflow Design

Simple factual queries use research and verification. Compliance, risk, audit, gap, assessment, and evaluation queries use research, compliance, risk, and verification.

The existing `AgentCollaborationBroker` records handoffs. Handoffs now preserve research findings/citations and complete compliance gaps/obligations/policy evaluations instead of forwarding only summary counts.

Durable workflow state is persisted in `agent_workflows`, including status, stage, plan, artifacts, checkpoints, retry count, and errors.
