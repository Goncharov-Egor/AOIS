import httpx
from datetime import datetime
from typing import Any

from app.ingestion.base import BaseIngestionProvider
from app.domain.raw_item import RawItemCreate


class HackerNewsProvider(BaseIngestionProvider):
    """Provider for Hacker News - free API, no key required."""
    
    BASE_URL = "https://hacker-news.firebaseio.com/v0"
    
    def __init__(self, source_id: int):
        self._source_id = source_id
    
    @property
    def source_name(self) -> str:
        return "hackernews"
    
    @property
    def source_type(self) -> str:
        return "news"
    
    async def fetch_new_items(self) -> list[RawItemCreate]:
        """Fetch top stories from Hacker News."""
        items: list[RawItemCreate] = []
        
        async with httpx.AsyncClient() as client:
            try:
                # Get top story IDs
                response = await client.get(
                    f"{self.BASE_URL}/topstories.json",
                    timeout=30.0,
                )
                
                if response.status_code != 200:
                    return items
                
                story_ids = response.json()[:30]  # Top 30 stories
                
                # Fetch each story
                for story_id in story_ids:
                    try:
                        story_response = await client.get(
                            f"{self.BASE_URL}/item/{story_id}.json",
                            timeout=10.0,
                        )
                        
                        if story_response.status_code == 200:
                            story = story_response.json()
                            item = self._parse_story(story)
                            if item:
                                items.append(item)
                                
                    except httpx.HTTPError:
                        continue
                        
            except httpx.HTTPError:
                pass
        
        return items
    
    def _parse_story(self, story: dict[str, Any]) -> RawItemCreate | None:
        """Parse a HN story into RawItemCreate."""
        if not story or story.get("type") != "story":
            return None
        
        title = story.get("title")
        if not title:
            return None
        
        external_id = str(story.get("id", ""))
        if not external_id:
            return None
        
        # HN stories often don't have text, use title as content
        text = story.get("text", "")
        content = text if text else title
        
        # Parse time
        time_val = story.get("time")
        published_at = datetime.utcfromtimestamp(time_val) if time_val else None
        
        return RawItemCreate(
            source_id=self._source_id,
            external_id=f"hn_{external_id}",
            title=self._normalize_text(title),
            content=self._normalize_text(content),
            url=story.get("url"),
            published_at=published_at,
            language="en",
            meta={
                "score": story.get("score", 0),
                "descendants": story.get("descendants", 0),
                "by": story.get("by", ""),
            },
        )
