from abc import ABC, abstractmethod
from src.hermes.processing.tasks import process_news_item
import asyncio
import httpx
from bs4 import BeautifulSoup
import hashlib

class BaseFetcher(ABC):
    @abstractmethod
    async def fetch(self):
        pass

    def dispatch(self, data):
        """
        Send raw data to Celery for processing.
        """
        process_news_item.delay(data)

class TwitterFetcher(BaseFetcher):
    async def fetch(self):
        while True:
            # Mocking twitter fetching for demonstration
            # In production: use tweepy stream or poll
            mock_tweet = {
                "source": "Twitter",
                "source_id": "tweet_12345",
                "title": "Breaking: Fed keeps rates unchanged.",
                "content": "The Federal Reserve announced today that interest rates will remain steady as inflation cools."
            }
            self.dispatch(mock_tweet)
            await asyncio.sleep(60) # Poll every minute

class ReutersFetcher(BaseFetcher):
    async def fetch(self):
        while True:
            # Mocking Reuters RSS fetcher
            mock_news = {
                "source": "Reuters",
                "source_id": "reuters_67890",
                "title": "Markets rally on cooling inflation data.",
                "content": "Stocks climbed on Wednesday following reports of a smaller-than-expected rise in consumer prices."
            }
            self.dispatch(mock_news)
            await asyncio.sleep(60) # Poll every minute

class BloombergFetcher(BaseFetcher):
    def __init__(self):
        self.url = "https://www.bloomberg.com/markets"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }

    async def fetch(self):
        """
        Scrapes Bloomberg Markets for latest headlines.
        Note: Production scrapers may need proxy rotation or Playwright/Selenium 
        for JavaScript-heavy pages and anti-bot measures.
        """
        while True:
            async with httpx.AsyncClient(headers=self.headers, follow_redirects=True) as client:
                try:
                    response = await client.get(self.url)
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.text, 'lxml')
                        # This selector is a common pattern for Bloomberg headlines, 
                        # though it may need frequent updates as their DOM changes.
                        articles = soup.find_all(['h3', 'a'], class_=lambda x: x and 'story' in x.lower())
                        
                        for article in articles:
                            title = article.get_text().strip()
                            if len(title) < 10: continue
                            
                            source_id = hashlib.md5(title.encode()).hexdigest()
                            
                            data = {
                                "source": "Bloomberg",
                                "source_id": f"bbg_{source_id}",
                                "title": title,
                                "content": "" # Scraping full content requires navigating to each link
                            }
                            self.dispatch(data)
                    
                    await asyncio.sleep(60) # Poll every minute
                except Exception as e:
                    print(f"Bloomberg Scraping Error: {e}")
                    await asyncio.sleep(60)
