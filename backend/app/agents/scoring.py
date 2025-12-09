from app.agents.base import BaseAgent
from app.domain.opportunity import OpportunityScore


SYSTEM_PROMPT = """You are an expert at evaluating business opportunities for a fast-moving product team.

Your task is to score an opportunity on 4 dimensions (1-5 scale):

1. speed_to_market (1-5):
   - 5: Can launch MVP in 1-2 days
   - 4: Can launch in 3-5 days
   - 3: Can launch in 1-2 weeks
   - 2: Requires 2-4 weeks
   - 1: Requires months of development

2. mvp_complexity (1-5):
   - 1: Very simple (landing page, basic form, simple automation)
   - 2: Simple (basic web app, simple integrations)
   - 3: Moderate (full-stack app, some complexity)
   - 4: Complex (multiple integrations, complex logic)
   - 5: Very complex (AI/ML, regulatory requirements, enterprise features)

3. market_size (1-5):
   - 5: Massive market ($1B+), many potential customers
   - 4: Large market ($100M+), significant customer base
   - 3: Medium market ($10M+), decent customer base
   - 2: Small market ($1M+), limited customers
   - 1: Niche market, very few potential customers

4. risk_level (1-5):
   - 1: Very low risk (proven market, clear demand)
   - 2: Low risk (similar solutions exist, validated need)
   - 3: Moderate risk (some uncertainty, needs validation)
   - 4: High risk (unproven market, regulatory concerns)
   - 5: Very high risk (speculative, major unknowns)

Respond in JSON format:
{
    "speed_to_market": 1-5,
    "mvp_complexity": 1-5,
    "market_size": 1-5,
    "risk_level": 1-5
}"""


class ScoringAgent(BaseAgent):
    """Agent that scores opportunities on multiple dimensions."""
    
    async def score_opportunity(
        self,
        title: str,
        summary: str,
        problem: str,
        suggested_solution: str,
        target_segment: str,
        geo: str | None,
        category: str,
    ) -> OpportunityScore:
        """Score an opportunity on multiple dimensions."""
        
        user_prompt = f"""Score this business opportunity:

TITLE: {title}
CATEGORY: {category}
GEOGRAPHY: {geo or 'Global'}

SUMMARY: {summary}

PROBLEM: {problem}

SUGGESTED SOLUTION: {suggested_solution}

TARGET SEGMENT: {target_segment}

Evaluate and score this opportunity on the 4 dimensions."""
        
        return await self._call_llm(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=OpportunityScore,
            temperature=0.3,  # Lower temperature for more consistent scoring
        )


def compute_support_strength(
    signals_count: int,
    sources_count: int,
    days_span: float,
) -> int:
    """Compute support strength score based on story metrics."""
    base = 1
    if signals_count >= 3:
        base += 1
    if signals_count >= 7:
        base += 1
    if sources_count >= 3:
        base += 1
    if days_span <= 30:
        base += 1  # Fast-developing story
    return min(base, 5)


def compute_total_score(score: OpportunityScore, support_strength: int) -> float:
    """Compute weighted total score."""
    return round(
        0.30 * score.speed_to_market +
        0.25 * (6 - score.mvp_complexity) +  # Invert: lower complexity = higher score
        0.20 * score.market_size +
        0.10 * (6 - score.risk_level) +  # Invert: lower risk = higher score
        0.15 * support_strength,
        2
    )
