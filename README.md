# Merlin

An algorithmic trading system that combines quantitative analysis with real-time news intelligence to generate trading signals.

## Overview

Merlin is composed of two main components:

| Component | Purpose | Stack |
|-----------|---------|-------|
| **Core Engine** | Technical analysis, backtesting & strategy optimization | Python · yfinance · vectorbt · matplotlib |
| **[Hermes](./hermes/)** | Real-time news aggregation, sentiment analysis & deduplication | FastAPI · Celery · Redis · PostgreSQL · pgvector · Sentence-BERT |

## Architecture

```
┌──────────────────────────────────────────────────────────┐
│                        Merlin                            │
│                                                          │
│  ┌─────────────────────┐    ┌──────────────────────────┐ │
│  │    Core Engine       │    │        Hermes            │ │
│  │                      │    │                          │ │
│  │  • Market Data       │◄───│  • News Ingestion       │ │
│  │  • Technical Signals │    │  • Sentiment (VADER)    │ │
│  │  • SMA Backtesting   │    │  • Dedup (SBERT)        │ │
│  │  • Portfolio Sim     │    │  • WebSocket Delivery   │ │
│  └─────────────────────┘    └──────────────────────────┘ │
│                                    │          │          │
│                              ┌─────┘          └─────┐    │
│                              ▼                      ▼    │
│                        ┌──────────┐          ┌─────────┐ │
│                        │PostgreSQL│          │  Redis   │ │
│                        │ pgvector │          │  Broker  │ │
│                        └──────────┘          └─────────┘ │
└──────────────────────────────────────────────────────────┘
```

## Features

### Core Engine (`main.py`)
- **Multi-asset support** — tracks AAPL, BTC-USD, TSLA, GC=F (Gold), NVDA
- **Technical indicators** — SMA-20, SMA-50, 30-day rolling volatility
- **Automated backtesting** — walk-forward SMA optimization with vectorbt
- **Visualization** — generates charts for moving averages, return distributions, and volatility

### Hermes News Aggregator (`hermes/`)
- **Async ingestion** from Bloomberg, Reuters, and Twitter
- **Sentiment scoring** via VADER for rapid signal generation
- **Semantic deduplication** using Sentence-BERT embeddings + pgvector
- **Real-time delivery** over FastAPI WebSocket

## Getting Started

### Prerequisites

- Python 3.10+
- Docker & Docker Compose (for Hermes infrastructure)

### 1. Clone & Setup

```bash
git clone <repo-url> && cd merlin
```

### 2. Core Engine

```bash
# Create venv & install dependencies
make install

# Run the backtesting engine
make run
```

### 3. Hermes (News Service)

```bash
cd hermes

# Start PostgreSQL (pgvector) & Redis
docker-compose up -d

# Install Python dependencies
pip install -r requirements.txt

# Initialize the database schema (one-time)
python -m src.hermes.models.db

# Start the Celery worker
celery -A src.hermes.core.celery worker --loglevel=info

# Start the ingestion engine
python -m src.hermes.main

# Start the API server
uvicorn src.hermes.api.main:app --reload
```

## Makefile Commands

```
make help       Show available commands
make install    Create venv & install dependencies
make run        Run the core engine
make clean      Remove temp files & caches
make lint       Run flake8 linter
```

## Project Structure

```
merlin/
├── main.py              # Core engine — backtesting & analysis
├── requirements.txt     # Core dependencies
├── Makefile             # Build automation
└── hermes/              # News aggregation microservice
    ├── docker-compose.yml
    ├── requirements.txt
    └── src/hermes/
        ├── api/         # FastAPI endpoints & WebSocket
        ├── core/        # Celery config & shared utilities
        ├── ingestion/   # Async news fetchers
        ├── models/      # SQLAlchemy models & DB schema
        ├── processing/  # Sentiment & deduplication workers
        └── main.py      # Ingestion entrypoint
```

## License

This project is for personal/research use.
