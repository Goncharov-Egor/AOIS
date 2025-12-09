import httpx
from datetime import datetime
import re

from app.ingestion.base import BaseIngestionProvider
from app.domain.raw_item import RawItemCreate


class GitHubTrendingProvider(BaseIngestionProvider):
    """Provider for GitHub Trending - scrapes trending repos, no API key needed."""
    
    BASE_URL = "https://api.github.com"
    
    # Topics relevant for business opportunities
    TOPICS = [
        "artificial-intelligence",
        "machine-learning",
        "fintech",
        "saas",
        "automation",
        "api",
        "developer-tools",
    ]
    
    def __init__(self, source_id: int):
        self._source_id = source_id
    
    @property
    def source_name(self) -> str:
        return "github_trending"
    
    @property
    def source_type(self) -> str:
        return "trend"
    
    async def fetch_new_items(self) -> list[RawItemCreate]:
        """Fetch trending repositories from GitHub."""
        items: list[RawItemCreate] = []
        
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "AOIS/1.0",
        }
        
        async with httpx.AsyncClient() as client:
            # Search for recently created popular repos
            try:
                # Get repos created in last 7 days with most stars
                response = await client.get(
                    f"{self.BASE_URL}/search/repositories",
                    params={
                        "q": "created:>2024-01-01 stars:>100",
                        "sort": "stars",
                        "order": "desc",
                        "per_page": 30,
                    },
                    headers=headers,
                    timeout=30.0,
                )
                
                if response.status_code == 200:
                    data = response.json()
                    repos = data.get("items", [])
                    
                    for repo in repos:
                        item = self._parse_repo(repo)
                        if item:
                            items.append(item)
                            
            except httpx.HTTPError:
                pass
            
            # Also search by topics
            for topic in self.TOPICS[:3]:  # Limit to avoid rate limiting
                try:
                    response = await client.get(
                        f"{self.BASE_URL}/search/repositories",
                        params={
                            "q": f"topic:{topic} stars:>50",
                            "sort": "updated",
                            "order": "desc",
                            "per_page": 10,
                        },
                        headers=headers,
                        timeout=30.0,
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        repos = data.get("items", [])
                        
                        for repo in repos:
                            item = self._parse_repo(repo, topic)
                            if item:
                                items.append(item)
                                
                except httpx.HTTPError:
                    continue
        
        return items
    
    def _parse_repo(self, repo: dict, topic: str | None = None) -> RawItemCreate | None:
        """Parse a GitHub repository."""
        name = repo.get("full_name")
        description = repo.get("description", "")
        
        if not name or not description:
            return None
        
        external_id = str(repo.get("id", ""))
        if not external_id:
            return None
        
        # Build content
        content = f"{name}: {description}"
        
        # Parse dates
        created_at = repo.get("created_at")
        published_at = None
        if created_at:
            try:
                published_at = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
                published_at = self._normalize_datetime(published_at)
            except ValueError:
                pass
        
        return RawItemCreate(
            source_id=self._source_id,
            external_id=f"gh_{external_id}",
            title=self._normalize_text(f"GitHub: {name}"),
            content=self._normalize_text(content),
            url=repo.get("html_url"),
            published_at=published_at,
            language=repo.get("language", "en"),
            meta={
                "stars": repo.get("stargazers_count", 0),
                "forks": repo.get("forks_count", 0),
                "topics": repo.get("topics", []),
                "search_topic": topic,
            },
        )
