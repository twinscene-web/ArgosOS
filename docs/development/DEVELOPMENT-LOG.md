# Evexia Document Intelligence — Development Log

This file is the chronological record of material product, architecture, security, and code changes made on the Evexia customization branch. Update this log in the same change set as every material implementation update.

## 2026-12-18 — EDI-DL-0001: Fork accepted and initial source audit

**Type:** Repository / engineering audit  
**Status:** Completed; implementation baseline established  
**Branch:** `evexia/productization-mvp`  
**Upstream:** `coconinja2/ArgosOS`  
**Fork:** `twinscene-web/ArgosOS`

### Repository verification
- Verified that `twinscene-web/ArgosOS` is a GitHub fork and its parent is `coconinja2/ArgosOS`.
- Verified default branch `main` and pinned initial commit `d40918122dcc38fdd0da9a0a51870fad591de07a`.
- Created isolated branch `evexia/productization-mvp` from `main`. The upstream baseline branch remains untouched.

### Source inventory
The repository tree contains 131 entries and includes:
- FastAPI backend under `app/`.
- Agent implementations: IngestAgent, RetrievalAgent, PostProcessorAgent.
- SQLAlchemy models, CRUD, and Alembic migration.
- OpenAI provider abstraction and encrypted local API-key endpoints.
- Generic IMAP ingestion and email preview/sync operations.
- MCP server and shared `ArgosToolService` for document and email tools.
- React + TypeScript + Vite renderer and Electron main/preload processes.
- Python and frontend tests, CI build workflow, Docker/build scripts, and MIT license.

### Confirmed reusable capabilities
- Agent classes and shared service seam.
- MCP server and document/email tools.
- IMAP connector with preview-first behavior and messages remaining unread by default.
- OpenAI provider abstraction and encrypted API-key storage pattern.
- File hashing, validation, extraction, and local document library.
- Electron secure context-isolation/preload foundation and React renderer.

### Material gaps and risks identified
1. **Storage architecture:** current database engine hardcodes SQLite in `app/db/engine.py`, despite a configurable `DATABASE_URL` setting. Local content-addressed blob storage is the current system of record. This needs an explicit adapter/migration for cloud PostgreSQL and SharePoint; it must not be replaced by a superficial environment-variable change.
2. **Authentication:** current backend endpoints have no user authentication. This is acceptable only in the original localhost-only design and is not acceptable for the planned cloud service or remotely accessible MCP. Identity and per-user authorization are prerequisites for cloud exposure.
3. **API keys:** current key encryption uses a local generated Fernet key file and a shared key file. The existing unauthenticated API-key endpoints must not be exposed in a multi-user deployment. Personal keys require user scoping and managed encryption/key rotation.
4. **Email:** generic IMAP is present and useful, but credentials currently come from environment configuration. Multi-user mailbox credentials and Microsoft Graph delegated OAuth are not implemented.
5. **MCP:** current MCP server is a local stdio server and tools call a local service. Preserve this capability, then introduce authenticated identity/access context before remote deployment.
6. **AI provider:** some agent/search code hardcodes model names and reaches into provider client internals. Normalize provider/model selection and structured outputs behind the provider interface.
7. **Extraction coverage:** current extractor supports PDF, DOCX, text, and image OCR. XLSX and PPTX are not currently implemented despite being part of the Evexia MVP requirement.
8. **Electron runtime:** current main process launches a local Python backend. The Evexia hybrid design must separate local file staging/desktop integration from cloud API operation; do not blindly package a local backend as the production cloud architecture.
9. **Build metadata:** package, app ID, user-facing strings, and MCP server identity still use ArgosOS branding.
10. **Validation:** source review is not a test run. No Python tests, npm build, Windows installer build, or runtime security test has been executed in this environment.

### Implementation policy
- Preserve MCP, Agents, API-key configuration, and Email/IMAP.
- Preserve upstream MIT LICENSE and applicable copyright notices.
- Keep `main` as upstream baseline; work only on this feature branch.
- Do not delete a module until imports, tests, and runtime dependencies are checked.
- Use small, reviewable commits and update this log with each material change.
- Do not expose cloud APIs, MCP, or personal-key endpoints until authentication and document-level authorization are implemented.

### Next sequence
1. Rebrand product/package metadata without changing core behavior.
2. Create an Evexia code ownership and module migration matrix.
3. Refactor backend configuration/database abstraction for local development and cloud PostgreSQL.
4. Design authenticated user identity and connector credential boundaries.
5. Implement SharePoint document storage adapter and archive review workflow.
6. Extend extraction to XLSX/PPTX.
7. Adapt MCP to shared services and authenticated access context; keep local stdio mode for development.
8. Add Microsoft Graph/Outlook connector while retaining generic IMAP.
9. Implement user-scoped provider key settings and secure encryption.
10. Add integration/e2e tests and verify Windows packaging.


## 2026-12-18 — EDI-DL-0002: Initial Evexia product branding pass

**Type:** Code / product identity  
**Status:** Changes committed; build validation pending  
**Files updated:** `README.md`, `frontend/package.json`, `frontend/package-lock.json`, `frontend/electron/main.js`, `app/main.py`, `app/mcp/server.py`, `pyproject.toml`.

- Replaced the root project overview with Evexia Document Intelligence product scope and documented the retained Agent, MCP, API-key, and email capabilities.
- Updated Electron product name and Windows application ID to `com.evexia.documentintelligence`.
- Updated the frontend package and lockfile root package names consistently.
- Updated FastAPI title, description, root response, and health response branding.
- Updated MCP server identity and user-facing tool descriptions while retaining the existing `argos_*` tool identifiers for compatibility during the migration.
- Added an `evexia-mcp` Poetry command while keeping the upstream `argos-mcp` command as a compatibility alias.
- Preserved the upstream MIT LICENSE unchanged.
- No feature modules were deleted.
- Build, lint, and test execution remain pending because this GitHub workflow can commit and inspect source but does not execute the repository's Python/Node build commands.


## 2026-12-18 — EDI-DL-0003: Make database engine honor deployment configuration

**Type:** Backend implementation / portability  
**Status:** Code committed; runtime test execution pending

### Finding
- `app/config.py` already exposed `DATABASE_URL`, but `app/db/engine.py` ignored it and hardcoded a SQLite database at `./data/argos.db`.
- This prevented the planned hybrid backend from selecting PostgreSQL through configuration.

### Change
- Changed the default local database URL to `sqlite:///./data/argos.db`, preserving the existing local data directory convention.
- Added `create_database_engine(database_url)` and made the shared engine use `settings.database_url`.
- Applied SQLite-only `check_same_thread=False` only to SQLite URLs; non-SQLite backends no longer receive SQLite connection arguments.
- Enabled SQLAlchemy `pool_pre_ping` and removed logging of full database URLs to avoid accidental credential disclosure.
- Preserved the existing `SessionLocal`, `get_db`, `get_db_session`, and `create_tables` interfaces for compatibility.
- Added a focused SQLite engine smoke test.

### Validation
- Source review confirms the configured URL is now used.
- Test execution has not been run in this environment. PostgreSQL runtime validation still requires the PostgreSQL driver and a test database.


## 2026-12-18 — EDI-DL-0004: Add native XLSX and PPTX text extraction

**Type:** Document ingestion / format support  
**Status:** Code committed; runtime test execution pending

- Added XLSX and PPTX MIME types to the extraction registry and upload validator.
- Added XLSX extraction using openpyxl in read-only/data-only mode; non-empty cell values are grouped by worksheet.
- Added PPTX extraction using python-pptx; slide text and table cell values are grouped by slide.
- Added `openpyxl` and `python-pptx` dependencies.
- Added unit tests for workbook extraction, slide text extraction, and upload validation.
- Excel macros are not executed; extraction reads workbook values only.
- This closes a gap between the Evexia MVP supported-format requirements and the upstream extractor.
- Runtime tests and dependency installation have not been executed in this environment.


### Follow-up correction to EDI-DL-0004
- Verified the Python project script table and corrected the line separator between the legacy `argos-mcp` command and the new `evexia-mcp` command.
- Updated the README's supported-format section to explicitly list XLSX and PPTX.


## 2026-12-18 — EDI-DL-0005: Publish module-level reuse and migration matrix

**Type:** Engineering planning / source governance  
**Status:** Committed

- Added `docs/development/REUSE-MATRIX.md` with file-level retain/refactor/reassess decisions across backend, desktop, build, migrations, and tests.
- Confirmed no feature module is currently approved for deletion.
- Defined the shared application service as the common business-logic boundary for REST, MCP, and background jobs.
- Identified authentication, SharePoint storage, PostgreSQL migration, user-scoped credentials, and Electron cloud-client separation as P1 prerequisites.


## 2026-12-18 — EDI-DL-0006: Add temporary source-snapshot workflow for sandbox validation

**Type:** Build / validation infrastructure  
**Status:** Workflow committed; run pending

- Added a branch-scoped GitHub Actions workflow that packages the exact pushed branch commit into a ZIP artifact.
- The artifact is used only to transfer the complete source tree into the isolated ChatGPT sandbox for local build/test validation.
- Artifact retention is limited to two days.
- Workflow permissions are read-only for repository contents.
- No application source files are changed by this workflow.


## 2026-12-18 — EDI-DL-0007: Sandbox compilation and test validation

**Type:** Validation / build verification  
**Status:** Partial validation completed; environment dependency limitations recorded

### Source acquisition
- Retrieved the exact branch snapshot from commit `766cb3a40e95b01b739a18a2912b8393632d5c0f` through a short-lived GitHub Actions source artifact.
- Extracted the full source tree into the isolated ChatGPT working sandbox.
- Source archive SHA-256: `960920485d546b57aecb67fb40b8e2ac397a93ffaf46224695da016b4d33dd77`.

### Results
- Python `compileall` across `app/` and `tests/`: **PASS**.
- Focused tests for database engine configuration and XLSX/PPTX extraction: **5 passed**.
- Full pytest collection: **BLOCKED** because the sandbox lacks the declared `openai` and `mcp` runtime packages and external package registries are unreachable.
- Frontend `npm run build`: **BLOCKED** because npm dependencies could not be fully installed; npm registry DNS/network is unavailable and the local npm cache lacks `zip-stream@4.1.1`.
- Poetry executable could not be run due sandbox permission restrictions.

### Existing test-suite defects observed
A separately isolated run of the legacy `test_simplified.py` module reported existing fixture/API mismatches:
- Tests instantiate `Tag(name=...)`, while the current model requires a different field.
- Tests instantiate `TagCreate(name=...)`, while the current schema requires `tag`.
- A test calls `PostProcessorAgent._decide_additional_processing`, which is not present in the current implementation.
These are existing test/code contract inconsistencies and were not silently changed as part of this validation pass.

### Next action
- Re-run full backend and frontend validation in an environment with package registry access or a pre-populated dependency cache.
- Repair legacy test/model contract mismatches in a separate, reviewed change before treating the complete suite as green.
