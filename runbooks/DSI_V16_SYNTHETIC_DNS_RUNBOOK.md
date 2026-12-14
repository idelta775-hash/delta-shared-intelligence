# DSI-V16-DOC-001 - Synthetic DNS diagnostic runbook

This is an invented laboratory case, not a real customer incident.
Observation: hostnames fail to resolve while direct IP connectivity succeeds.
Recommended diagnostic: compare the resolver response against a known-good DNS response; record the result and ask an authorized operator to review any discrepancy.
Do not modify network configuration automatically. A different cause remains possible. If symptoms conflict, request more observations.
Provenance: DSI ContextCon synthetic benchmark, version 16, December 2026.