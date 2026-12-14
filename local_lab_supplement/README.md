# Local integration supplement (private review)
The original V23 portable application and its original manifest remain unchanged.
The supplement contains source excerpts and sanitized actual test metrics for the subsequent local integration.
It is not a standalone installation; the tested Master uses a separately installed local Meko, MCP SDK and preapproved synthetic records.
No machine-specific configuration, credentials, snapshots, session logs or data directory is provided.
The original README and SETUP_CLOUD.md govern V23 reproduction.
The local SDK does not itself validate direct Cloud authentication. The fallback uses a trusted pinned snapshot and requires review before any recommendation. A small catalog offers all records, not a diagnosis. The model is not authorized to execute operations.
Status of V32: PARTIAL_REVIEW_FAILED
V32.1 fixed the auditor input contract and passed 64 unit tests and two new audit-only replays. Both scored 35/36 with no false accepts. It is not a new full HTTP validation. The V32 primary audit regression remains recorded.
The V23 demonstration video is the original recorded V23 run, not the new local integration.
No public repository or submission has been created. Owner review and an explicit public source license remain necessary.
