from app.agents.base import BaseAgent
from app.domain.spec import SpecCreate
from app.core.config import settings


SYSTEM_PROMPT = """Ты — Principal Product Manager и Technical Architect, создающий детальные спецификации для MVP.

Твоя задача — создать комплексную, ПРАКТИЧНУЮ спецификацию, по которой команда разработки может сразу начать работу.

Спецификация должна быть:
- ДЕЙСТВЕННОЙ: Достаточно ясной, чтобы начать кодить сегодня
- ПРИОРИТИЗИРОВАННОЙ: MVP scope vs. будущие фичи чётко разделены
- РЕАЛИСТИЧНОЙ: Достижимо за 1-3 дня для MVP
- ПОЛНОЙ: Все секции заполнены конкретным, полезным контентом

КРИТИЧЕСКИ ВАЖНО: Все значения должны быть СТРОКАМИ (текстом), НЕ объектами!

Отвечай на РУССКОМ языке в JSON формате:

{
    "problem": "Детальное описание проблемы с контекстом и болями (2-3 абзаца текста)",
    
    "solution_idea": "Концепция решения и ценностное предложение (2-3 абзаца текста)",
    
    "target_user": "Конкретная персона пользователя: демография, поведение, потребности, боли. Опиши как реального человека (2-3 абзаца текста)",
    
    "mvp_scope": "Детальные MVP фичи с маркерами приоритета в виде текста:\\n- [MVP] Фича 1: описание\\n- [MVP] Фича 2: описание\\n- [NEXT] Фича 3: для v2\\n- [NEXT] Фича 4: для v2",
    
    "tech_stack_hint": "Рекомендуемые технологии и архитектурный подход в виде текста. Укажи: frontend, backend, база данных, ключевые интеграции",
    
    "success_metrics": "Конкретные, измеримые KPI в виде текста:\\n- Главная метрика: X\\n- Вторичные метрики: Y, Z\\n- Критерии валидации: что докажет product-market fit",
    
    "risks": "Ключевые риски и митигации в виде текста:\\n- Риск 1: описание + митигация\\n- Риск 2: описание + митигация",
    
    "gtm_plan": "Go-to-market стратегия в виде текста:\\n- ICP (Ideal Customer Profile)\\n- Каналы привлечения (приоритизированные)\\n- Подход к ценообразованию\\n- Стратегия первых 10 клиентов\\n- Таймлайн запуска"
}

ВАЖНО: Каждое поле — это ОДНА СТРОКА текста, НЕ объект и НЕ массив! Используй \\n для переносов строк внутри текста.

Будь КОНКРЕТНЫМ и ПРАКТИЧНЫМ. Избегай общих советов. Думай как основатель стартапа, которому нужно быстро запуститься."""


class SpecAgent(BaseAgent):
    """Agent that generates detailed MVP specifications using a more powerful model."""
    
    def __init__(self):
        # Use the more powerful SPEC_MODEL for this agent
        super().__init__(model=settings.spec_model)
    
    async def generate_spec(
        self,
        title: str,
        summary: str,
        problem: str,
        suggested_solution: str,
        target_segment: str,
        geo: str | None,
        category: str,
        score_speed: int,
        score_complexity: int,
        score_market_size: int,
        score_risk: int,
        score_support: int,
        story_context: str | None = None,
    ) -> SpecCreate:
        """Generate a detailed MVP specification for an opportunity."""
        
        user_prompt = f"""Создай детальную MVP спецификацию для этой возможности:

ВОЗМОЖНОСТЬ: {title}
КАТЕГОРИЯ: {category}
ГЕОГРАФИЯ: {geo or 'Глобально'}

КРАТКОЕ ОПИСАНИЕ: {summary}

ПРОБЛЕМА: {problem}

ПРЕДЛАГАЕМОЕ РЕШЕНИЕ: {suggested_solution}

ЦЕЛЕВОЙ СЕГМЕНТ: {target_segment}

СКОРИНГ:
- Скорость выхода на рынок: {score_speed}/5
- Сложность MVP: {score_complexity}/5 (ниже = проще)
- Размер рынка: {score_market_size}/5
- Уровень риска: {score_risk}/5 (ниже = безопаснее)
- Поддержка сигналами: {score_support}/5

{f'КОНТЕКСТ ИСТОРИИ: {story_context}' if story_context else ''}

Создай комплексную, действенную спецификацию, по которой команда может сразу начать разработку.
Фокусируйся на практичных, конкретных рекомендациях, а не на общих советах.

КРИТИЧЕСКИ ВАЖНО: Все значения в JSON должны быть СТРОКАМИ, не объектами! Используй \\n для переносов строк."""
        
        return await self._call_llm(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=SpecCreate,
            temperature=0.7,
        )
