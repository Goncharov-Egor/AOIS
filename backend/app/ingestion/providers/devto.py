import httpx
from datetime import datetime

from app.ingestion.base import BaseIngestionProvider
from app.domain.raw_item import RawItemCreate


class DevToProvider(BaseIngestionProvider):
    """Provider for Dev.to - free API, no key required."""
    
    BASE_URL = "https://dev.to/api"
    
    # Tags relevant for business/tech opportunities
    TAGS = [
        "startup",
        "saas",
        "ai",
        "machinelearning",
        "fintech",
        "productivity",
        "business",
        "entrepreneurship",
    ]
    
    def __init__(self, source_id: int):
        self._source_id = source_id
    
    @property
    def source_name(self) -> str:
        return "devto"
    
    @property
    def source_type(self) -> str:
        return "social"
    
    async def fetch_new_items(self) -> list[RawItemCreate]:
        """Fetch articles from Dev.to."""
        items: list[RawItemCreate] = []
        
        async with httpx.AsyncClient() as client:
            # Get top articles
            try:
                response = await client.get(
                    f"{self.BASE_URL}/articles",
                    params={
                        "top": 7,  # Top articles from last 7 days
                        "per_page": 30,
                    },
                    timeout=30.0,
                )
                
                if response.status_code == 200:
                    articles = response.json()
                    for article in articles:
                        item = self._parse_article(article)
                        if item:
                            items.append(item)
                            
            except httpx.HTTPError:
                pass
            
            # Get articles by tags
            for tag in self.TAGS[:4]:  # Limit requests
                try:
                    response = await client.get(
                        f"{self.BASE_URL}/articles",
                        params={
                            "tag": tag,
                            "per_page": 10,
                        },
                        timeout=30.0,
                    )
                    
                    if response.status_code == 200:
                        articles = response.json()
                        for article in articles:
                            item = self._parse_article(article, tag)
                            if item:
                                items.append(item)
                                
                except httpx.HTTPError:
                    continue
        
        return items
    
    def _parse_article(self, article: dict, search_tag: str | None = None) -> RawItemCreate | None:
        """Parse a Dev.to article."""
        title = article.get("title")
        description = article.get("description", "")
        
        if not title:
            return None
        
        external_id = str(article.get("id", ""))
        if not external_id:
            return None
        
        content = f"{title}. {description}"
        
        # Parse date
        published_at_str = article.get("published_at")
        published_at = None
        if published_at_str:
            try:
                published_at = datetime.fromisoformat(published_at_str.replace("Z", "+00:00"))
                published_at = self._normalize_datetime(published_at)
            except ValueError:
                pass
        
        return RawItemCreate(
            source_id=self._source_id,
            external_id=f"devto_{external_id}",
            title=self._normalize_text(title),
            content=self._normalize_text(content),
            url=article.get("url"),
            published_at=published_at,
            language="en",
            meta={
                "reactions": article.get("public_reactions_count", 0),
                "comments": article.get("comments_count", 0),
                "tags": article.get("tag_list", []),
                "search_tag": search_tag,
                "reading_time": article.get("reading_time_minutes", 0),
            },
        )
