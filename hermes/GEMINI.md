# Hermes Project Guidelines

This document serves as the foundational mandate for all development activities within the `hermes` news aggregator service. Adhere to these standards to ensure consistency, reliability, and performance.

## 1. Architectural Philosophy
- **Lightweight & Async:** Prioritize `asyncio` for I/O-bound tasks (fetching, API) and Celery for CPU-bound tasks (NLP, Embedding).
- **Signal-to-Noise:** Every component must contribute to reducing noise. Deduplication is not optional.
- **Micro-batching:** When processing high-frequency streams (like Twitter), prefer micro-batching to reduce database overhead.

## 2. Core Constraints
- **Database:** PostgreSQL with `pgvector` is the source of truth for all processed news and embeddings.
- **Broker:** Redis 7+ for Celery and potentially Pub/Sub for real-time delivery.
- **NLP Models:**
  - Sentiment: `vaderSentiment` (lexicon-based, fast).
  - Deduplication: `sentence-transformers/all-MiniLM-L6-v2` (384-dimensional vectors).
- **Concurrency:** Use `httpx` for all HTTP requests; do not use `requests`.

## 3. Engineering Standards
- **Typing:** Strict type hinting with `mypy` compatibility is required for all new code.
- **Validation:** Use `Pydantic` models for all data ingestion and API response schemas.
- **Error Handling:** Fetchers must never crash the main ingestion loop. Use robust try-except blocks with exponential backoff for external APIs.
- **Testing:**
  - Unit tests for NLP logic using `pytest`.
  - Integration tests for the `pgvector` similarity search.
  - Mock all external API responses (Twitter, Bloomberg) in tests.

## 4. Development Workflow
- **Surgical Edits:** When modifying fetchers or tasks, ensure existing logic for sentiment/deduplication is preserved.
- **Database Migrations:** Use SQLAlchemy models as the reference. Any schema change requires an explicit verification step for `pgvector` compatibility.
- **Dependency Management:** All new libraries must be added to `requirements.txt` with exact versions.

## 5. Fetcher implementation Rules
- **User-Agents:** Always rotate or provide a modern browser User-Agent for scrapers.
- **Polling Intervals:** Be respectful of source rate limits. Default to 60s for scrapers unless specified otherwise.
- **Deduplication ID:** If a source doesn't provide a unique ID, generate a deterministic hash of the title/content using `hashlib.md5`.
