import asyncio
from src.hermes.ingestion.fetchers import TwitterFetcher, ReutersFetcher, BloombergFetcher
from src.hermes.models.db import init_db

async def start_ingestors():
    """
    Starts all news ingestors concurrently.
    """
    twitter = TwitterFetcher()
    reuters = ReutersFetcher()
    bloomberg = BloombergFetcher()
    
    # Run fetchers in parallel
    await asyncio.gather(
        twitter.fetch(),
        reuters.fetch(),
        bloomberg.fetch()
    )

if __name__ == "__main__":
    # Initialize database
    init_db()
    
    # Run ingestion loop
    print("Starting Hermes ingestion engine...")
    try:
        asyncio.run(start_ingestors())
    except KeyboardInterrupt:
        print("Ingestion engine stopped.")
