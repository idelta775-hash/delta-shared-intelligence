# Reproduce using your own Meko Cloud datapack
1. Install the Python dependencies. Run the unit tests.
2. Use https://cloud.mekodata.ai/ to create a new private synthetic datapack. Upload the six supplied runbooks. Wait for indexing. Do not upload real customer data.
3. Configure a separate Codex home and sign in using the official client. Configure MCP server name meko_contextcon and endpoint https://mcp.mekodata.ai/mcp. Use official OAuth login. Do not copy an existing person's credentials.
4. In interactive Codex, create two conversations in YOUR exact datapack using conversation_create. Agent identities: dsi-auditor and dsi-diagnostic. Approve each synthetic write individually. Record both conversation IDs.
5. In the auditor conversation, use memory_add exactly once with the exact memory value from trusted_chunks.json. Approve the individual synthetic record. If the result is uncertain, search before any retry; do not duplicate it.
6. Optional: create a synthetic conversation trace using conversation_add_message. The demonstration did so previously. Put the returned message ID in bootstrap.local.json as trace_id.
7. Copy bootstrap.example.json to bootstrap.local.json. Fill the real IDs and local executable/home paths. Run python bootstrap_registry.py. It performs six read-only lookups and builds local_config.json only if all six indexed chunks and the approved DNS memory exactly match the trusted synthetic source. If the service changes text segmentation, review the new chunks rather than disabling verification.
8. Run START.bat and use the local dashboard. Run a new benchmark explicitly. ChatGPT/Meko quotas apply.
9. Optional independent learning demo: python learning.py prepare; python learning.py approve; review the one interactive approval; python learning.py verify. Do not repeat a write with an uncertain outcome.
Official documentation: https://docs.mekodata.ai/use-meko/connect/ and https://docs.mekodata.ai/reference/mcp-server/
This is a reproducible setup guide, not a preauthenticated installer. Do not expose the loopback server publicly.

## Readiness and safe human review (V33)
Run python preflight.py or inspect /api/preflight before a live benchmark. Missing/invalid local configuration blocks inference without using account quota. A successful local check does not prove Cloud connectivity.
For optional human escalation, run python human_review.py prepare, then write, then verify, following PRESENTATION_README.md. The write intent is reserved exclusively across processes; an uncertain reservation must be reconciled, not removed or retried automatically. No human attestation is supplied with the package.
