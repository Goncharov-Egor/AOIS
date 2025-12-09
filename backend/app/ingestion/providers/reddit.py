import httpx
from datetime import datetime
from typing import Any

from app.ingestion.base import BaseIngestionProvider
from app.domain.raw_item import RawItemCreate
from app.core.config import settings


class RedditProvider(BaseIngestionProvider):
    """Provider for Reddit - free API for trends and discussions."""
    
    BASE_URL = "https://www.reddit.com"
    
    # Subreddits relevant for business opportunities
    SUBREDDITS = [
        "startups",
        "entrepreneur",
        "smallbusiness",
        "SaaS",
        "fintech",
        "artificial",
        "technology",
        "business",
        "investing",
    ]
    
    def __init__(self, source_id: int):
        self._source_id = source_id
    
    @property
    def source_name(self) -> str:
        return "reddit"
    
    @property
    def source_type(self) -> str:
        return "social"
    
    async def fetch_new_items(self) -> list[RawItemCreate]:
        """Fetch hot posts from relevant subreddits."""
        items: list[RawItemCreate] = []
        
        headers = {
            "User-Agent": "AOIS/1.0 (Opportunity Intelligence System)"
        }
        
        async with httpx.AsyncClient() as client:
            for subreddit in self.SUBREDDITS:
                try:
                    response = await client.get(
                        f"{self.BASE_URL}/r/{subreddit}/hot.json",
                        params={"limit": 10},
                        headers=headers,
                        timeout=30.0,
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        posts = data.get("data", {}).get("children", [])
                        
                        for post in posts:
                            item = self._parse_post(post.get("data", {}), subreddit)
                            if item:
                                items.append(item)
                                
                except httpx.HTTPError:
                    continue
        
        return items
    
    def _parse_post(self, post: dict[str, Any], subreddit: str) -> RawItemCreate | None:
        """Parse a Reddit post into RawItemCreate."""
        title = post.get("title")
        selftext = post.get("selftext", "")
        
        if not title:
            return None
        
        # Skip very short posts
        content = f"{title}. {selftext}" if selftext else title
        if len(content) < 50:
            return None
        
        external_id = post.get("id", "")
        if not external_id:
            return None
        
        # Parse created time
        created_utc = post.get("created_utc")
        published_at = datetime.utcfromtimestamp(created_utc) if created_utc else None
        
        return RawItemCreate(
            source_id=self._source_id,
            external_id=f"reddit_{external_id}",
            title=self._normalize_text(title),
            content=self._normalize_text(content),
            url=f"https://reddit.com{post.get('permalink', '')}",
            published_at=published_at,
            language="en",
            meta={
                "subreddit": subreddit,
                "score": post.get("score", 0),
                "num_comments": post.get("num_comments", 0),
                "upvote_ratio": post.get("upvote_ratio", 0),
            },
        )
