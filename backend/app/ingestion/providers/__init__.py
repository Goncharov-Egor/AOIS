# Ingestion providers
from app.ingestion.providers.newsapi import NewsAPIProvider
from app.ingestion.providers.mock import MockNewsProvider
from app.ingestion.providers.reddit import RedditProvider
from app.ingestion.providers.hackernews import HackerNewsProvider
from app.ingestion.providers.rss_feeds import RSSFeedsProvider
from app.ingestion.providers.producthunt import ProductHuntProvider
from app.ingestion.providers.github_trending import GitHubTrendingProvider
from app.ingestion.providers.devto import DevToProvider

__all__ = [
    "NewsAPIProvider",
    "MockNewsProvider",
    "RedditProvider",
    "HackerNewsProvider",
    "RSSFeedsProvider",
    "ProductHuntProvider",
    "GitHubTrendingProvider",
    "DevToProvider",
]
