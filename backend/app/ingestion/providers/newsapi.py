import httpx
from datetime import datetime, timedelta
from typing import Any

from app.ingestion.base import BaseIngestionProvider
from app.domain.raw_item import RawItemCreate
from app.core.config import settings


class NewsAPIProvider(BaseIngestionProvider):
    """Provider for NewsAPI.org - real news data source."""
    
    BASE_URL = "https://newsapi.org/v2"
    
    def __init__(self, source_id: int):
        self._source_id = source_id
        self._api_key = settings.newsapi_key
    
    @property
    def source_name(self) -> str:
        return "newsapi"
    
    @property
    def source_type(self) -> str:
        return "news"
    
    async def fetch_new_items(self) -> list[RawItemCreate]:
        """Fetch latest news from NewsAPI."""
        if not self._api_key:
            return []
        
        items: list[RawItemCreate] = []
        
        # Search for business/tech news
        queries = [
            "AI regulation",
            "startup funding",
            "fintech",
            "healthcare technology",
            "government tender",
        ]
        
        async with httpx.AsyncClient() as client:
            for query in queries:
                try:
                    response = await client.get(
                        f"{self.BASE_URL}/everything",
                        params={
                            "q": query,
                            "language": "en",
                            "sortBy": "publishedAt",
                            "pageSize": 10,
                            "from": (datetime.utcnow() - timedelta(days=7)).isoformat(),
                        },
                        headers={"X-Api-Key": self._api_key},
                        timeout=30.0,
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        articles = data.get("articles", [])
                        
                        for article in articles:
                            item = self._parse_article(article)
                            if item:
                                items.append(item)
                                
                except httpx.HTTPError:
                    continue
        
        return items
    
    def _parse_article(self, article: dict[str, Any]) -> RawItemCreate | None:
        """Parse a NewsAPI article into RawItemCreate."""
        title = article.get("title")
        content = article.get("content") or article.get("description")
        
        if not title or not content:
            return None
        
        # Create unique external ID
        external_id = article.get("url", "")
        if not external_id:
            return None
        
        # Parse published date
        published_at = None
        if pub_str := article.get("publishedAt"):
            try:
                published_at = datetime.fromisoformat(pub_str.replace("Z", "+00:00"))
            except ValueError:
                pass
        
        return RawItemCreate(
            source_id=self._source_id,
            external_id=external_id,
            title=self._normalize_text(title),
            content=self._normalize_text(content),
            url=article.get("url"),
            published_at=published_at,
            language="en",
            meta={
                "author": article.get("author"),
                "source_name": article.get("source", {}).get("name"),
            },
        )
