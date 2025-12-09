from openai import AsyncOpenAI
from pydantic import BaseModel
from typing import TypeVar, Type
import json

from app.core.config import settings

T = TypeVar("T", bound=BaseModel)


class BaseAgent:
    """Base class for LLM agents with structured output."""
    
    def __init__(self, model: str | None = None):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = model or settings.agent_model
    
    async def _call_llm(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: Type[T],
        temperature: float = 0.7,
    ) -> T:
        """Call LLM with structured output using JSON mode."""
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"},
            temperature=temperature,
        )
        
        content = response.choices[0].message.content
        if not content:
            raise ValueError("Empty response from LLM")
        
        data = json.loads(content)
        return response_model.model_validate(data)
    
    async def _call_llm_list(
        self,
        system_prompt: str,
        user_prompt: str,
        item_model: Type[T],
        list_key: str = "items",
        temperature: float = 0.7,
    ) -> list[T]:
        """Call LLM expecting a list of items in response."""
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"},
            temperature=temperature,
        )
        
        content = response.choices[0].message.content
        if not content:
            return []
        
        data = json.loads(content)
        items_data = data.get(list_key, [])
        
        return [item_model.model_validate(item) for item in items_data]
