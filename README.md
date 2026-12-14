# Delta Shared Intelligence — ContextCon lab
A synthetic ISP support prototype using Meko Cloud, an existing authenticated Codex CLI, and a separate review session. No real tickets or network/billing actions. The app reads six known context families, checks exact IDs and content hashes, compares full relevant documents against the same documents with the DNS record replaced by an approved shared memory, then reviews the latter independently. The dashboard reports results, not simulated success.

## Setup
Python 3.12 was used. Install requirements in an isolated virtual environment. Install and authenticate Codex through its official login and configure the Meko MCP server named meko_contextcon using the official OAuth procedure. Create your own synthetic datapack and conversations, upload six synthetic runbooks, store an approved synthetic DNS memory, and establish its provenance. See local_config.example.json for shape. IDs/hashes must be obtained from actual MCP responses for YOUR datapack. No tokens are included or required in source. Keep local_config.json and state/ private. The provided setup is not a one-click Cloud bootstrap.
Run python -m pytest -q, then START.bat or python -m uvicorn app:app --host 127.0.0.1 --port 18783. Browse http://127.0.0.1:18783. Run the benchmark explicitly via the UI or python engine.py. Four Codex sessions plus six live reads; account quotas apply. No autonomous writes; a human-approved memory was established separately in the initial lab.

## Evaluation limitations
Fixed authored synthetic cases; not independent blind evaluation. Same provider/default model across separate processes. Six family-keyed retrievals, not one search per ticket. No fresh human escalation write in this app. Comparison includes differing review overhead; no claim of reduced cost. Cache counts are reported separately. Source records are exact-match allowlisted. Local SQLite stores run reports, not Meko memory. Do not use for real customer data or public deployment.

## Components
FastAPI, Uvicorn, Pydantic, Pytest, HTTPX (installed versions pinned), Python SQLite, official Codex OAuth + Meko MCP. Promptfoo, MCP SDK, LangGraph and PydanticAI evaluated as alternatives, not integrated. Review dependencies, licenses and security before publication.

## Learning cycle
Run python learning.py prepare to execute the fixed virtual power-supply simulator. Run python learning.py approve in an interactive terminal; review the exact one-memory request and approve only that call in Codex. This persists a local write intent BEFORE launch. If the outcome is uncertain, do not reissue it. Run python learning.py verify for one fresh read-only context search from the diagnostic identity. Verification compares the exact text and datapack, checks the auditor identity, and runs a repeat and incompatible-case simulation. The dashboard displays the result. This is a separate learning demonstration; the 36-ticket benchmark uses the prior DNS memory. The simulated power case is not a real repair. No operational access is provided.

See SETUP_CLOUD.md for read-only registry bootstrap and seed data. The included video is a recorded browser walkthrough of an executed lab run, not a live run. No public deployment or registration is included.


## Current presentation
See PRESENTATION_README.md. The new package contains one current film, not the original V23 MP4. Historical receipt descriptions refer to the earlier run.


## V33 update
Use CHECK_SETUP.bat or python preflight.py to check local readiness. Human-review write intents are exclusive and verified before reconciliation. The presentation records prior actual execution results, not V33 live Cloud validation.


## ContextCon presentation
Track: Never Solve It Twice. The recorded walkthrough is available in the repository release **v33-contextcon**. All results are from synthetic laboratory cases; not production, not an independent trial. The video explains the observed increase in input tokens and the still-pending real human attestation.

## Source availability
This repository is public for review. No additional open-source license is granted by this publication; third-party dependencies retain their own licenses.
