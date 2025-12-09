import httpx
import xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import Any

from app.ingestion.base import BaseIngestionProvider
from app.domain.raw_item import RawItemCreate


class RSSFeedsProvider(BaseIngestionProvider):
    """Provider for RSS feeds - free, no API key required."""
    
    # Curated list of free RSS feeds for business/tech news
    FEEDS = [
        # Tech & Startups
        {"url": "https://techcrunch.com/feed/", "name": "TechCrunch", "lang": "en"},
        {"url": "https://feeds.feedburner.com/venturebeat/SZYF", "name": "VentureBeat", "lang": "en"},
        {"url": "https://www.wired.com/feed/rss", "name": "Wired", "lang": "en"},
        {"url": "https://feeds.arstechnica.com/arstechnica/technology-lab", "name": "ArsTechnica", "lang": "en"},
        
        # Business
        {"url": "https://feeds.bloomberg.com/technology/news.rss", "name": "Bloomberg Tech", "lang": "en"},
        {"url": "https://www.economist.com/business/rss.xml", "name": "Economist Business", "lang": "en"},
        
        # AI & ML
        {"url": "https://www.artificialintelligence-news.com/feed/", "name": "AI News", "lang": "en"},
        
        # Russian sources
        {"url": "https://vc.ru/rss/all", "name": "VC.ru", "lang": "ru"},
        {"url": "https://habr.com/ru/rss/best/daily/", "name": "Habr", "lang": "ru"},
        {"url": "https://www.rbc.ru/v10/helper/rss/news.rss", "name": "RBC", "lang": "ru"},
        {"url": "https://www.kommersant.ru/RSS/news.xml", "name": "Kommersant", "lang": "ru"},
        {"url": "https://lenta.ru/rss/news", "name": "Lenta.ru", "lang": "ru"},
        
        # Fintech
        {"url": "https://www.finextra.com/rss/headlines.aspx", "name": "Finextra", "lang": "en"},
    ]
    
    def __init__(self, source_id: int):
        self._source_id = source_id
    
    @property
    def source_name(self) -> str:
        return "rss_feeds"
    
    @property
    def source_type(self) -> str:
        return "news"
    
    async def fetch_new_items(self) -> list[RawItemCreate]:
        """Fetch items from all RSS feeds."""
        items: list[RawItemCreate] = []
        
        async with httpx.AsyncClient() as client:
            for feed in self.FEEDS:
                try:
                    response = await client.get(
                        feed["url"],
                        timeout=15.0,
                        follow_redirects=True,
                        headers={"User-Agent": "AOIS/1.0"},
                    )
                    
                    if response.status_code == 200:
                        feed_items = self._parse_feed(
                            response.text,
                            feed["name"],
                            feed["lang"],
                        )
                        items.extend(feed_items)
                        
                except (httpx.HTTPError, ET.ParseError):
                    continue
        
        return items
    
    def _parse_feed(
        self,
        xml_content: str,
        feed_name: str,
        lang: str,
    ) -> list[RawItemCreate]:
        """Parse RSS/Atom feed XML."""
        items: list[RawItemCreate] = []
        
        try:
            root = ET.fromstring(xml_content)
            
            # Handle both RSS and Atom formats
            if root.tag == "rss":
                entries = root.findall(".//item")
            else:
                # Atom format
                ns = {"atom": "http://www.w3.org/2005/Atom"}
                entries = root.findall(".//atom:entry", ns)
                if not entries:
                    entries = root.findall(".//entry")
            
            for entry in entries[:15]:  # Limit per feed
                item = self._parse_entry(entry, feed_name, lang)
                if item:
                    items.append(item)
                    
        except ET.ParseError:
            pass
        
        return items
    
    def _parse_entry(
        self,
        entry: ET.Element,
        feed_name: str,
        lang: str,
    ) -> RawItemCreate | None:
        """Parse a single RSS/Atom entry."""
        # Try different tag names for title
        title_elem = entry.find("title")
        title = title_elem.text if title_elem is not None else None
        
        if not title:
            return None
        
        # Try different tag names for content/description
        content = ""
        for tag in ["description", "content", "summary", "content:encoded"]:
            content_elem = entry.find(tag)
            if content_elem is not None and content_elem.text:
                content = content_elem.text
                break
        
        if not content:
            content = title
        
        # Try different tag names for link
        link = ""
        link_elem = entry.find("link")
        if link_elem is not None:
            link = link_elem.text or link_elem.get("href", "")
        
        # Generate external ID from link or title
        external_id = link or title
        if not external_id:
            return None
        
        # Parse published date
        published_at = None
        for tag in ["pubDate", "published", "updated", "dc:date"]:
            date_elem = entry.find(tag)
            if date_elem is not None and date_elem.text:
                try:
                    published_at = parsedate_to_datetime(date_elem.text)
                except (ValueError, TypeError):
                    try:
                        # Try ISO format
                        published_at = datetime.fromisoformat(
                            date_elem.text.replace("Z", "+00:00")
                        )
                    except ValueError:
                        pass
                break
        
        # Normalize datetime
        published_at = self._normalize_datetime(published_at)
        
        # Clean HTML from content
        content = self._strip_html(content)
        
        return RawItemCreate(
            source_id=self._source_id,
            external_id=f"rss_{hash(external_id) % 10**10}",
            title=self._normalize_text(title),
            content=self._normalize_text(content[:2000]),  # Limit content length
            url=link if link else None,
            published_at=published_at,
            language=lang,
            meta={
                "feed_name": feed_name,
            },
        )
    
    def _strip_html(self, text: str) -> str:
        """Remove HTML tags from text."""
        import re
        clean = re.sub(r'<[^>]+>', '', text)
        clean = re.sub(r'&[a-zA-Z]+;', ' ', clean)
        return clean
