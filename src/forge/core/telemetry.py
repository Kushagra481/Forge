import time
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field

# Pricing reference ($ per 1K tokens)
MODEL_PRICING: Dict[str, Dict[str, float]] = {
    "gpt-4o": {"input": 0.005, "output": 0.015},
    "gpt-4o-mini": {"input": 0.00015, "output": 0.0006},
    "claude-3-5-sonnet": {"input": 0.003, "output": 0.015},
    "claude-3-haiku": {"input": 0.00025, "output": 0.00125},
    "bedrock-titan": {"input": 0.0001, "output": 0.0002},
    "mock": {"input": 0.0, "output": 0.0},
}

class LLMUsageMetric(BaseModel):
    run_id: str
    agent_id: str
    model_provider: str
    model_name: str
    input_tokens: int
    output_tokens: int
    latency_seconds: float
    estimated_cost: float
    timestamp: float = Field(default_factory=time.time)

class CostTracker:
    def __init__(self):
        self._records: list[LLMUsageMetric] = []

    def calculate_cost(self, model_name: str, input_tokens: int, output_tokens: int) -> float:
        pricing = MODEL_PRICING.get(model_name.lower(), MODEL_PRICING["gpt-4o-mini"])
        input_cost = (input_tokens / 1000.0) * pricing["input"]
        output_cost = (output_tokens / 1000.0) * pricing["output"]
        return round(input_cost + output_cost, 6)

    def record_usage(
        self,
        run_id: str,
        agent_id: str,
        model_provider: str,
        model_name: str,
        input_tokens: int,
        output_tokens: int,
        latency_seconds: float
    ) -> LLMUsageMetric:
        cost = self.calculate_cost(model_name, input_tokens, output_tokens)
        metric = LLMUsageMetric(
            run_id=run_id,
            agent_id=agent_id,
            model_provider=model_provider,
            model_name=model_name,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_seconds=latency_seconds,
            estimated_cost=cost
        )
        self._records.append(metric)
        return metric

    def get_run_total_cost(self, run_id: str) -> float:
        return sum(m.estimated_cost for m in self._records if m.run_id == run_id)

    def get_run_total_tokens(self, run_id: str) -> int:
        return sum(m.input_tokens + m.output_tokens for m in self._records if m.run_id == run_id)

cost_tracker = CostTracker()
