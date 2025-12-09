import httpx
from datetime import datetime

from app.ingestion.base import BaseIngestionProvider
from app.domain.raw_item import RawItemCreate
from app.core.config import settings


class ProductHuntProvider(BaseIngestionProvider):
    """Provider for Product Hunt - requires free API key."""
    
    BASE_URL = "https://api.producthunt.com/v2/api/graphql"
    
    def __init__(self, source_id: int):
        self._source_id = source_id
        self._api_key = settings.producthunt_token
    
    @property
    def source_name(self) -> str:
        return "producthunt"
    
    @property
    def source_type(self) -> str:
        return "trend"
    
    async def fetch_new_items(self) -> list[RawItemCreate]:
        """Fetch trending products from Product Hunt."""
        if not self._api_key:
            return []
        
        items: list[RawItemCreate] = []
        
        query = """
        query {
            posts(first: 20, order: VOTES) {
                edges {
                    node {
                        id
                        name
                        tagline
                        description
                        url
                        votesCount
                        commentsCount
                        createdAt
                        topics {
                            edges {
                                node {
                                    name
                                }
                            }
                        }
                    }
                }
            }
        }
        """
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    self.BASE_URL,
                    json={"query": query},
                    headers={
                        "Authorization": f"Bearer {self._api_key}",
                        "Content-Type": "application/json",
                    },
                    timeout=30.0,
                )
                
                if response.status_code == 200:
                    data = response.json()
                    posts = data.get("data", {}).get("posts", {}).get("edges", [])
                    
                    for edge in posts:
                        post = edge.get("node", {})
                        item = self._parse_post(post)
                        if item:
                            items.append(item)
                            
            except httpx.HTTPError:
                pass
        
        return items
    
    def _parse_post(self, post: dict) -> RawItemCreate | None:
        """Parse a Product Hunt post."""
        name = post.get("name")
        tagline = post.get("tagline", "")
        description = post.get("description", "")
        
        if not name:
            return None
        
        content = f"{name}: {tagline}. {description}"
        
        external_id = post.get("id", "")
        if not external_id:
            return None
        
        # Parse topics
        topics = []
        for topic_edge in post.get("topics", {}).get("edges", []):
            topic_name = topic_edge.get("node", {}).get("name")
            if topic_name:
                topics.append(topic_name)
        
        # Parse date
        created_at = post.get("createdAt")
        published_at = None
        if created_at:
            try:
                published_at = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
                published_at = self._normalize_datetime(published_at)
            except ValueError:
                pass
        
        return RawItemCreate(
            source_id=self._source_id,
            external_id=f"ph_{external_id}",
            title=self._normalize_text(f"{name} - {tagline}"),
            content=self._normalize_text(content),
            url=post.get("url"),
            published_at=published_at,
            language="en",
            meta={
                "votes": post.get("votesCount", 0),
                "comments": post.get("commentsCount", 0),
                "topics": topics,
            },
        )
