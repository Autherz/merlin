import os
# Force CPU for torch
os.environ["CUDA_VISIBLE_DEVICES"] = ""

from src.hermes.core.celery import celery_app
from src.hermes.models.db import SessionLocal, NewsArticle
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from sentence_transformers import SentenceTransformer
import numpy as np
from sqlalchemy import text
import torch

# Initialize models globally for the worker to reuse
analyzer = SentimentIntensityAnalyzer()
device = "cpu"
model = SentenceTransformer('all-MiniLM-L6-v2', device=device)

SIMILARITY_THRESHOLD = 0.85

@celery_app.task
def process_news_item(data):
    """
    Processes a raw news item: sentiment analysis, embedding, and deduplication.
    """
    db = SessionLocal()
    try:
        source = data.get("source")
        source_id = data.get("source_id")
        title = data.get("title", "")
        content = data.get("content", "")
        
        # 1. Sentiment Analysis
        sentiment = analyzer.polarity_scores(title + " " + content)
        compound_score = sentiment['compound']
        
        # 2. Embedding Generation
        embedding = model.encode(title + " " + content)
        
        # 3. Semantic Deduplication
        # Look for similar articles in the last 24 hours
        is_duplicate = check_duplicate(db, embedding)
        
        if not is_duplicate:
            new_article = NewsArticle(
                source=source,
                source_id=source_id,
                title=title,
                content=content,
                sentiment_score=compound_score,
                embedding=embedding.tolist()
            )
            db.add(new_article)
            db.commit()
            return f"Processed new article from {source}"
        else:
            return f"Skipped duplicate article from {source}"
            
    except Exception as e:
        db.rollback()
        return f"Error processing item: {str(e)}"
    finally:
        db.close()

def check_duplicate(db, embedding):
    # Using pgvector cosine distance (1 - cosine similarity)
    # distance < (1 - 0.85) = 0.15
    limit = 0.15
    query = text("""
        SELECT 1 FROM news_articles 
        WHERE embedding <=> CAST(:embedding AS vector) < :limit
        AND timestamp > NOW() - INTERVAL '24 hours'
        LIMIT 1
    """)
    result = db.execute(query, {"embedding": embedding.tolist(), "limit": limit}).fetchone()
    return result is not None
