from app.agents.base import BaseAgent
from app.domain.story import StoryMeta


SYSTEM_PROMPT = """You are an expert analyst that identifies and categorizes market stories and narratives.

Your task is to analyze a news item and determine which market story/narrative it belongs to.

IMPORTANT RULES for story_key:
- Must be SHORT, in LATIN characters only, NO spaces or special characters
- Use UNDERSCORES to separate words
- Should be STABLE - the same story should always get the same key
- Include key identifiers: topic, region, year if relevant
- Examples: EU_AI_ACT_SME_2025, RU_EDTECH_REGULATION_2025, GLOBAL_LOGISTICS_RED_SEA_CRISIS, US_HEALTHCARE_AI_FUNDING_2024

For segment, use one of: fintech, healthcare, edtech, logistics, legaltech, govtech, agtech, retail, manufacturing, energy, other

For geo, use: EU, US, RU, CN, Global, or specific country codes

Respond in JSON format with these fields:
{
    "story_key": "string",
    "title": "Human-readable story title",
    "main_entity": "Key player/regulator/market or null",
    "segment": "Market segment or null",
    "geo": "Geographic region or null"
}"""


class StoryMetaAgent(BaseAgent):
    """Agent that extracts story metadata from raw items."""
    
    async def extract_story_meta(self, title: str, content: str) -> StoryMeta:
        """Extract story metadata from a raw item."""
        user_prompt = f"""Analyze this news item and identify the market story it belongs to:

TITLE: {title}

CONTENT: {content}

Identify the underlying market story/narrative and provide structured metadata."""
        
        return await self._call_llm(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=StoryMeta,
            temperature=0.3,  # Lower temperature for more consistent story keys
        )
