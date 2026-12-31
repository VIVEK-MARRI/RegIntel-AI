# Citation Validation

The canonical pipeline validates that every retained citation chunk:
- Exists in the database
- Belongs to the document associated with the evidence
- Belongs to the authorized organization

Invalid citations are removed and exposed through response warnings. The response includes material claims, evidence IDs, citations, verification status, warnings, temporal applicability, and abstention reasons.
