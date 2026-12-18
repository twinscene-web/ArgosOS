# Evexia Document Intelligence

AI-assisted document intake, version recommendation, archiving, and search for Evexia.

**Project status:** Productization in progress. This branch is based on the MIT-licensed ArgosOS upstream and preserves its reusable Agent, MCP, API-key, and email capabilities while adapting the product for Evexia's hybrid architecture.

## Product workflow

1. Drag documents into the Windows desktop application.
2. Extract text and metadata; generate an AI summary and classification suggestions.
3. Check exact duplicates and likely historical versions.
4. Recommend a filename, business version, and archive destination.
5. Review and confirm before any external archive write.
6. Store the primary copy in SharePoint and optionally synchronize policy-approved files to GitHub.
7. Search authorized documents using keywords and natural language.

## Platform capabilities retained from upstream

- Agent orchestration for ingestion, retrieval, and post-processing.
- MCP server and document/email tools.
- OpenAI provider abstraction and API-key configuration foundation.
- Generic IMAP email ingestion with preview-first, read-only-by-default behavior.
- Electron + React/TypeScript desktop client.
- FastAPI backend, file extraction, SHA-256 duplicate detection, and local development storage.

These capabilities are being adapted, not removed. Cloud deployment will require authentication, per-user authorization, managed credentials, and connector-specific permission checks before endpoints are exposed remotely.

## Supported document formats

- PDF, DOCX, XLSX, PPTX, TXT, Markdown, CSV.
- PNG, JPG/JPEG, GIF, BMP, TIFF, and WebP images through OCR/Vision-assisted extraction where configured.

Excel workbooks are opened in read-only/data-only mode; macros are not executed. PowerPoint extraction reads slide text and table cells.

## Target architecture

- `frontend/`: Electron + React + TypeScript desktop client.
- `app/`: FastAPI backend, shared services, agents, MCP, LLM providers, email ingestion, and extraction.
- `connectors/` (planned): SharePoint, Outlook/Graph, generic IMAP, and GitHub adapters.
- `docs/`: architecture, product, security, and development decision records.
- `tests/`: backend and integration tests.

## Development

### Requirements
- Python 3.11+
- Node.js 18+
- Poetry
- Windows development environment for the primary target; other platforms may be used for backend development.

### Run backend tests
```bash
poetry install
poetry run pytest
```

### Run desktop development build
```bash
cd frontend
npm ci
npm run build
```

The upstream desktop currently starts a local FastAPI process. The Evexia hybrid architecture will separate local desktop integration from the cloud API runtime in a later migration step. Do not treat the current local backend process as the final cloud deployment design.

## Development records

- [Development Log](docs/development/DEVELOPMENT-LOG.md)
- [Upstream MIT License](LICENSE)

## Security notes

- Do not commit API keys, OAuth tokens, mailbox credentials, or real company documents.
- The current upstream API-key and document endpoints were designed for a localhost-only desktop process and are not ready for remote multi-user deployment.
- Do not expose the current MCP stdio tools as a remote endpoint until authentication and per-user document authorization are implemented.
- Preserve the upstream MIT license and applicable copyright notices.
