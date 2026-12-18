# Evexia Code Reuse and Migration Matrix

**Baseline:** `coconinja2/ArgosOS` main at `d40918122dcc38fdd0da9a0a51870fad591de07a`  
**Working branch:** `evexia/productization-mvp`  
**Last reviewed:** 2026-12-18

This matrix guides incremental productization. "Retain" means preserve the capability, not that the current implementation is production-ready.

## Backend

| Upstream path | Decision | Evexia target / work | Priority |
|---|---|---|---|
| `app/agents/ingest_agent.py` | Retain + refactor | Keep ingestion orchestration; move file persistence and AI calls behind interfaces; add reviewable extraction/analysis states | P1 |
| `app/agents/retrieval_agent.py` | Retain + refactor | Replace generated SQL/tag-only search with authorized keyword + semantic retrieval | P1 |
| `app/agents/postprocessor_agent.py` | Retain + refactor | Keep answer synthesis; enforce retrieval grounding and citations | P2 |
| `app/tools/service.py` | Retain + refactor | Make this the shared application service layer for REST, MCP, and background jobs | P1 |
| `app/mcp/server.py` | Retain + adapt | Keep stdio mode; add authenticated remote transport only after identity and access-control design | P2 |
| `app/email_ingest/imap_connector.py` | Retain | Keep generic IMAP; add Outlook/Graph connector and per-mailbox configuration | P2 |
| `app/llm/provider.py` | Retain + extend | Stable provider interface, structured outputs, usage and error metadata | P1 |
| `app/llm/openai_provider.py` | Retain + refactor | Remove hardcoded model choices; support request-scoped organization/personal credentials | P1 |
| `app/config.py` | Retain + refactor | Separate local, cloud, secret, connector, and feature configuration | P1 |
| `app/db/engine.py` | Retain + refactor | Configurable SQLAlchemy URL; SQLite local/test and PostgreSQL cloud | P1 |
| `app/db/models.py`, `crud.py`, `schemas.py` | Retain + extend | Add users, documents/versions, storage locations, connector accounts, jobs, and audit entities | P1 |
| `app/files/text_extractor.py` | Retain + extend | PDF/DOCX/XLSX/PPTX/TXT extraction with provenance and extraction status | P1 |
| `app/utils/hash.py`, `validation.py` | Retain + review | Deterministic hashing, MIME/signature validation, safe filenames | P1 |
| `app/main.py` | Refactor substantially | Thin versioned API routes, auth dependencies, request-scoped services; no unauthenticated cloud exposure | P1 |

## Desktop

| Upstream path | Decision | Evexia target / work | Priority |
|---|---|---|---|
| `frontend/electron/main.js` | Retain + refactor | Secure Windows shell, local file handoff, signed auto-update, remove production dependency on spawning local cloud backend | P1 |
| `frontend/electron/preload.js` | Retain + harden | Narrow typed IPC surface; validate payloads and remove unrestricted store/API pass-through | P1 |
| `frontend/src/App.tsx` | Retain as temporary baseline | Split into Inbox, Archive Review, Search, Settings feature modules | P1 |
| `frontend/src/components/*` | Selective retain | Reuse accessible components after design-system review | P2 |
| `frontend/src/hooks/useElectron.ts` | Retain + refactor | Typed client API and robust offline/error state | P1 |
| `frontend/package.json` | Retain + rebrand | Windows-first product identity, update channel, release signing | P1 |

## Build, migration, and tests

| Upstream path | Decision | Evexia target / work | Priority |
|---|---|---|---|
| `alembic/` and `alembic.ini` | Retain + extend | Versioned schema migration; no production create_all as schema management | P1 |
| `tests/test_*.py` | Retain + repair | Fix stale/inconsistent tests, add auth, storage, extraction, MCP, email, and API contract tests | P1 |
| `.github/workflows/build.yml` | Retain + refactor | CI checks, tests, Windows packaging, signed release workflow | P1 |
| `Dockerfile*`, `docker-compose.yml` | Retain selectively | Cloud backend/worker development and deployment | P2 |
| `build.sh`, `start.py`, `start-standalone.py` | Reassess | Separate desktop development startup from cloud backend deployment | P2 |
| `docs/media/*`, `docs/assets/*` | Retain initially | Keep upstream demo references until documentation is rewritten; remove only when unreferenced | P3 |
| `LICENSE` | Preserve unchanged | MIT attribution and upstream notices remain | Mandatory |

## Removal policy

No feature module is currently approved for deletion. Candidate cleanup is limited to generated artifacts, stale demos, duplicated documentation, and platform build paths only after reference checks and CI verification.

## Implemented on this branch

- Evexia product branding in README, Electron package identity, FastAPI metadata, and MCP server identity.
- Configurable SQLAlchemy database engine; SQLite remains the local default and PostgreSQL can be selected through `DATABASE_URL` when its driver is installed.
- XLSX extraction grouped by worksheet and PPTX extraction grouped by slide/table.
- Upload validation for XLSX and PPTX.
- Focused unit tests added for database engine initialization and Office extraction. Execution is still pending.
