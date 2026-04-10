from fastapi import FastAPI, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from src.hermes.models.db import SessionLocal, NewsArticle
from typing import List, Optional
import json
import asyncio

app = FastAPI(title="Hermes API", description="News aggregator and sentiment service for Merlin trading project")

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/api/v1/news/latest")
def get_latest_news(limit: int = 10, db: Session = Depends(get_db)):
    """
    Returns the most recent processed news with sentiment scores.
    """
    return db.query(NewsArticle).order_by(NewsArticle.timestamp.desc()).limit(limit).all()

@app.websocket("/api/v1/news/stream")
async def news_stream(websocket: WebSocket, db: Session = Depends(get_db)):
    """
    WebSocket for real-time news delivery to Merlin.
    In a production scenario, we'd use a Pub/Sub mechanism (like Redis) 
    to push updates as soon as they are processed.
    """
    await websocket.accept()
    last_id = 0
    try:
        while True:
            # Poll database for new articles since last check
            articles = db.query(NewsArticle).filter(NewsArticle.id > last_id).order_by(NewsArticle.id.asc()).all()
            for article in articles:
                data = {
                    "id": article.id,
                    "source": article.source,
                    "title": article.title,
                    "sentiment": article.sentiment_score,
                    "timestamp": article.timestamp.isoformat()
                }
                await websocket.send_text(json.dumps(data))
                last_id = article.id
            
            await asyncio.sleep(2) # Check every 2 seconds
    except WebSocketDisconnect:
        print("Merlin disconnected from news stream")
