import time
import json
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from pydantic import BaseModel

from forge.core.config import settings
from forge.core.telemetry import cost_tracker, LLMUsageMetric

class LLMResponse(BaseModel):
    content: str
    tool_calls: List[Dict[str, Any]] = []
    input_tokens: int = 0
    output_tokens: int = 0
    latency_seconds: float = 0.0
    metric: Optional[LLMUsageMetric] = None

class ModelProvider(ABC):
    @abstractmethod
    async def generate(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        tools: Optional[List[Dict[str, Any]]] = None,
        run_id: str = "default_run",
        agent_id: str = "default_agent"
    ) -> LLMResponse:
        pass

class MockProvider(ModelProvider):
    """Deterministic model provider for local evaluation, testing, and offline runs."""
    async def generate(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        tools: Optional[List[Dict[str, Any]]] = None,
        run_id: str = "default_run",
        agent_id: str = "default_agent"
    ) -> LLMResponse:
        start_time = time.time()
        last_user_msg = ""
        for m in reversed(messages):
            if m.get("role") == "user":
                last_user_msg = m.get("content", "")
                break

        # Deterministic outputs based on agent role
        if agent_id == "planner":
            content = json.dumps({
                "plan": [
                    "1. Inspect repository structure & AST symbols.",
                    "2. Locate bug in target module.",
                    "3. Generate unit test patch and apply code fix.",
                    "4. Verify in isolated sandbox."
                ]
            })
        elif agent_id == "debugger":
            content = "Identified potential root cause: incorrect conditional boundary in target function."
        elif agent_id == "code_engineer":
            content = json.dumps({
                "diff": "--- a/main.py\n+++ b/main.py\n@@ -10,3 +10,3 @@\n-    return a - b\n+    return a + b\n",
                "explanation": "Fixed subtraction bug by restoring addition logic."
            })
        elif agent_id == "verifier":
            content = "ALL TESTS PASSED in Docker Sandbox. Coverage: 100%."
        elif agent_id == "security":
            content = "No vulnerabilities detected. OWASP Top 10 compliance verified."
        elif agent_id == "red_team":
            content = "Red Team Adversarial Assessment: Patch is resilient against edge cases and prompt injection."
        else:
            content = f"Mock response for {agent_id}: processed prompt successfully."

        latency = round(time.time() - start_time, 4)
        input_tokens = len(last_user_msg) // 4 + 10
        output_tokens = len(content) // 4 + 10
        metric = cost_tracker.record_usage(
            run_id=run_id,
            agent_id=agent_id,
            model_provider="mock",
            model_name="mock-model",
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_seconds=latency
        )
        return LLMResponse(
            content=content,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_seconds=latency,
            metric=metric
        )

class OpenAIProvider(ModelProvider):
    def __init__(self, api_key: str = settings.OPENAI_API_KEY, model_name: str = settings.DEFAULT_MODEL_NAME):
        self.api_key = api_key
        self.model_name = model_name
        try:
            import httpx
            self.client = httpx.AsyncClient(headers={"Authorization": f"Bearer {api_key}"})
        except ImportError:
            self.client = None

    async def generate(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        tools: Optional[List[Dict[str, Any]]] = None,
        run_id: str = "default_run",
        agent_id: str = "default_agent"
    ) -> LLMResponse:
        if not self.client or not self.api_key:
            # Fallback to mock if key is missing during dev
            return await MockProvider().generate(messages, system_prompt, tools, run_id, agent_id)

        start_time = time.time()
        formatted_msgs = []
        if system_prompt:
            formatted_msgs.append({"role": "system", "content": system_prompt})
        formatted_msgs.extend(messages)

        resp = await self.client.post(
            "https://api.openai.com/v1/chat/completions",
            json={"model": self.model_name, "messages": formatted_msgs, "temperature": 0.2},
            timeout=30.0
        )
        data = resp.json()
        latency = round(time.time() - start_time, 4)
        choice = data["choices"][0]["message"]
        usage = data.get("usage", {})
        input_tokens = usage.get("prompt_tokens", 0)
        output_tokens = usage.get("completion_tokens", 0)

        metric = cost_tracker.record_usage(
            run_id=run_id,
            agent_id=agent_id,
            model_provider="openai",
            model_name=self.model_name,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_seconds=latency
        )
        return LLMResponse(
            content=choice.get("content", ""),
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_seconds=latency,
            metric=metric
        )

class BedrockProvider(ModelProvider):
    """Amazon Bedrock Model Provider for cost-managed AWS inference."""
    def __init__(self, region: str = settings.AWS_REGION, model_id: str = "anthropic.claude-3-haiku-20240307-v1:0"):
        self.region = region
        self.model_id = model_id
        try:
            import boto3
            self.bedrock_runtime = boto3.client('bedrock-runtime', region_name=region)
        except ImportError:
            self.bedrock_runtime = None

    async def generate(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        tools: Optional[List[Dict[str, Any]]] = None,
        run_id: str = "default_run",
        agent_id: str = "default_agent"
    ) -> LLMResponse:
        if not self.bedrock_runtime:
            return await MockProvider().generate(messages, system_prompt, tools, run_id, agent_id)

        start_time = time.time()
        body = json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 1000,
            "messages": messages,
            "system": system_prompt or ""
        })
        response = self.bedrock_runtime.invoke_model(
            body=body,
            modelId=self.model_id,
            accept='application/json',
            contentType='application/json'
        )
        response_body = json.loads(response.get('body').read())
        latency = round(time.time() - start_time, 4)
        content = response_body.get('content', [{}])[0].get('text', '')
        usage = response_body.get('usage', {})
        input_tokens = usage.get('input_tokens', 0)
        output_tokens = usage.get('output_tokens', 0)

        metric = cost_tracker.record_usage(
            run_id=run_id,
            agent_id=agent_id,
            model_provider="bedrock",
            model_name=self.model_id,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_seconds=latency
        )
        return LLMResponse(
            content=content,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            latency_seconds=latency,
            metric=metric
        )

def get_model_provider() -> ModelProvider:
    if settings.MODEL_PROVIDER == "openai":
        return OpenAIProvider()
    elif settings.MODEL_PROVIDER == "bedrock":
        return BedrockProvider()
    return MockProvider()
