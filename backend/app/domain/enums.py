from enum import Enum


class OpportunityCategory(str, Enum):
    """8 types of opportunities as defined in the presentation."""
    REGULATORY = "regulatory"      # Regulatory-based
    GEO = "geo"                    # Geo-market openings
    COMPETITOR = "competitor"      # Competitor weakness
    ARBITRAGE = "arbitrage"        # Tech-enabled arbitrage
    TREND = "trend"                # Emerging trends
    UNDERSERVED = "underserved"    # Underserved segments
    PAIN = "pain"                  # Acute pain points
    TENDER = "tender"              # Tender opportunities


class OpportunityStatus(str, Enum):
    """Status of an opportunity in the pipeline."""
    NEW = "new"
    IN_REVIEW = "in_review"
    SELECTED = "selected"
    REJECTED = "rejected"


class SourceType(str, Enum):
    """Types of data sources."""
    NEWS = "news"
    TENDER = "tender"
    REGULATION = "regulation"
    SOCIAL = "social"
    MARKET = "market"
    TREND = "trend"
