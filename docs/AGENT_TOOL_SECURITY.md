# Agent Tool Security

Agent tools are not granted arbitrary SQL, Python, filesystem, or network access. Research retrieval is organization-scoped through canonical RAG and the request principal.

Agent API endpoints require an access principal and pass `organization_id` through agent context. Verification validates evidence against the authorized organization before accepting it.
