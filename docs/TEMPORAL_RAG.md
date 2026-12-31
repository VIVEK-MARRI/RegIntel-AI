# Temporal RAG

The document model stores publication, effective, expiry, amendment, repeal, supersession, and jurisdiction metadata.

Intelligence queries accept `as_of_date`. Dense and BM25 hybrid retrieval apply effective-date, expiry-date, and repeal-date constraints where available. Unknown dates are not inferred or converted to dates.

This prevents a historical query from being answered solely by the newest lexical or semantic match.
