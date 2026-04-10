# Hermes News Aggregator

Hermes is a high-frequency news aggregation service designed for the **Merlin** trading system. It fetches data from Bloomberg, Reuters, and Twitter, performs semantic deduplication using **Sentence-BERT**, and analyzes sentiment with **VADER** to provide high-signal trading alerts.

## Architecture Overview

-   **Ingestion:** Asynchronous fetchers for Twitter, Reuters, and Bloomberg.
-   **Broker:** Redis for distributing tasks to workers.
-   **Processing:** Celery workers that handle:
    -   **Sentiment:** VADER for rapid scoring.
    -   **Deduplication:** Semantic similarity via `pgvector` and `Sentence-BERT`.
-   **Storage:** PostgreSQL with `pgvector`.
-   **Distribution:** FastAPI WebSocket for real-time delivery to Merlin.

## Getting Started

### 1. Start Infrastructure
Run the following to start the database and message broker:
```bash
docker-compose up -d
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Components

**Start the Database Schema (One-time):**
```bash
python -m src.hermes.models.db
```

**Start the Celery Worker:**
```bash
celery -A src.hermes.core.celery worker --loglevel=info
```

**Start the Ingestion Engine:**
```bash
python -m src.hermes.main
```

**Start the API Server:**
```bash
uvicorn src.hermes.api.main:app --reload
```

## API Endpoints

-   `GET /api/v1/news/latest`: Retrieve the most recent processed news articles.
-   `WS /api/v1/news/stream`: WebSocket for real-time streaming of signals.
