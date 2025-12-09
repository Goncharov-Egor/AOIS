import uuid
from datetime import datetime, timedelta
import random

from app.ingestion.base import BaseIngestionProvider
from app.domain.raw_item import RawItemCreate


class MockNewsProvider(BaseIngestionProvider):
    """Mock provider for development and testing."""
    
    def __init__(self, source_id: int):
        self._source_id = source_id
    
    @property
    def source_name(self) -> str:
        return "mock_news"
    
    @property
    def source_type(self) -> str:
        return "news"
    
    async def fetch_new_items(self) -> list[RawItemCreate]:
        """Generate mock news items for testing."""
        mock_data = [
            {
                "title": "EU AI Act: New Compliance Requirements for SMEs Coming in 2025",
                "content": """The European Union's AI Act is set to impose new compliance requirements 
                on small and medium enterprises starting Q2 2025. Companies using AI systems for 
                customer service, HR decisions, or financial assessments will need to implement 
                transparency measures and risk assessments. Industry experts estimate compliance 
                costs could range from €50,000 to €500,000 depending on company size and AI usage. 
                This creates significant demand for compliance consulting and automated compliance tools.""",
                "segment": "regulatory",
                "geo": "EU",
            },
            {
                "title": "Russian EdTech Market Sees 40% Growth Amid New Digital Education Standards",
                "content": """Russia's Ministry of Education announced new digital education standards 
                requiring all schools to implement learning management systems by 2026. The EdTech 
                market in Russia grew 40% YoY, reaching $2.1B. Major gaps exist in adaptive learning 
                platforms for K-12 and vocational training. Local players struggle with content 
                quality while international platforms face regulatory barriers.""",
                "segment": "edtech",
                "geo": "RU",
            },
            {
                "title": "Red Sea Shipping Crisis Creates Logistics Tech Opportunities",
                "content": """The ongoing Red Sea shipping disruptions have increased demand for 
                real-time cargo tracking and route optimization solutions. Shipping costs from 
                Asia to Europe increased 300% in the past month. Companies are seeking AI-powered 
                logistics platforms that can dynamically reroute shipments and predict delays. 
                The crisis is expected to persist through 2025, creating sustained demand.""",
                "segment": "logistics",
                "geo": "Global",
            },
            {
                "title": "Healthcare AI Startups Face Funding Crunch Despite Growing Demand",
                "content": """Despite record demand for AI-powered diagnostic tools, healthcare AI 
                startups are struggling to raise Series A funding. Investors cite long sales cycles 
                and regulatory complexity. However, hospitals report 6-month waitlists for radiology 
                AI solutions. The gap between demand and available solutions creates opportunities 
                for well-funded players to capture market share.""",
                "segment": "healthcare",
                "geo": "US",
            },
            {
                "title": "Government Tender: Digital Transformation of Municipal Services",
                "content": """The Moscow city government announced a $50M tender for digital 
                transformation of municipal services. Requirements include citizen portal, 
                document processing automation, and AI-powered chatbot for citizen inquiries. 
                Deadline for proposals: March 2025. Previous similar tenders were won by 
                consortiums of local IT companies.""",
                "segment": "govtech",
                "geo": "RU",
            },
            {
                "title": "Fintech Unicorn Struggles with Customer Retention",
                "content": """Major fintech player Revolut reported 25% customer churn in the 
                SME segment. Users cite poor customer support and limited integration options. 
                Competitors focusing on niche verticals (restaurants, e-commerce) are gaining 
                market share. The SME banking market remains underserved with significant 
                opportunities for specialized solutions.""",
                "segment": "fintech",
                "geo": "EU",
            },
            {
                "title": "Emerging Trend: AI-Powered Legal Document Analysis",
                "content": """Law firms are increasingly adopting AI tools for contract analysis 
                and due diligence. The market grew 85% in 2024. Key pain points include accuracy 
                of multi-language documents and integration with existing document management 
                systems. Most solutions focus on English, leaving significant gaps in other 
                major legal markets.""",
                "segment": "legaltech",
                "geo": "Global",
            },
            {
                "title": "Agricultural Tech: Precision Farming Adoption Accelerates",
                "content": """Precision farming technology adoption in Eastern Europe increased 
                60% as farmers seek to optimize yields amid rising input costs. Key demand areas 
                include soil analysis, drone-based crop monitoring, and automated irrigation. 
                Most existing solutions are priced for large farms, leaving smallholders underserved. 
                Government subsidies for agtech are expected in 2025.""",
                "segment": "agtech",
                "geo": "EU",
            },
        ]
        
        items: list[RawItemCreate] = []
        
        for i, data in enumerate(mock_data):
            # Generate unique external ID
            external_id = f"mock_{uuid.uuid4().hex[:8]}_{i}"
            
            # Random published date within last 7 days
            days_ago = random.randint(0, 6)
            hours_ago = random.randint(0, 23)
            published_at = datetime.utcnow() - timedelta(days=days_ago, hours=hours_ago)
            
            items.append(
                RawItemCreate(
                    source_id=self._source_id,
                    external_id=external_id,
                    title=self._normalize_text(data["title"]),
                    content=self._normalize_text(data["content"]),
                    url=f"https://example.com/news/{external_id}",
                    published_at=published_at,
                    language="en",
                    meta={
                        "segment": data["segment"],
                        "geo": data["geo"],
                        "mock": True,
                    },
                )
            )
        
        return items
