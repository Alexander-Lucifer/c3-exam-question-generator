"""Unified LLM client wrapper with retry logic, JSON mode, token logging, and mock support."""

import json
import os
import time
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv

_MAX_RETRIES = 3
_BACKOFF_BASE = 2.0

load_dotenv()


class LLMClient(ABC):
    """Abstract base for LLM providers."""

    @abstractmethod
    def generate_json(self, prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> Dict[str, Any]:
        """Generate a JSON response from the LLM."""
        ...

    @abstractmethod
    def generate_text(self, prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> str:
        """Generate a plain-text response from the LLM."""
        ...


class OpenAIClient(LLMClient):
    """OpenAI API wrapper."""

    def __init__(self, model_name: str = "gpt-4o-mini", api_key: Optional[str] = None):
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise ImportError("openai package required for OpenAIClient") from exc
        self.client = OpenAI(api_key=api_key or os.getenv("LLM_API_KEY"))
        self.model_name = model_name

    def _call(self, messages: List[Dict[str, str]], temperature: float, max_tokens: int, json_mode: bool) -> Dict[str, Any]:
        kwargs: Dict[str, Any] = dict(
            model=self.model_name,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        start = time.time()
        resp = self.client.chat.completions.create(**kwargs)
        latency = time.time() - start
        content = resp.choices[0].message.content or "{}"
        usage = resp.usage
        token_log = {
            "input_tokens": getattr(usage, "prompt_tokens", 0) if usage else 0,
            "output_tokens": getattr(usage, "completion_tokens", 0) if usage else 0,
            "latency_seconds": round(latency, 3),
        }
        return {"content": content, "tokens": token_log}

    def generate_json(self, prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> Dict[str, Any]:
        result = self._call(
            [{"role": "user", "content": prompt}],
            temperature,
            max_tokens,
            json_mode=True,
        )
        return json.loads(result["content"])

    def generate_text(self, prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> str:
        result = self._call(
            [{"role": "user", "content": prompt}],
            temperature,
            max_tokens,
            json_mode=False,
        )
        return result["content"]


class MockClient(LLMClient):
    """Offline mock client with pre-cached realistic responses for testing without an API key."""

    def __init__(self, model_name: str = "mock-model", api_key: Optional[str] = None):
        self.model_name = model_name

    def _cached(self, prompt: str) -> str:
        import re
        # Detect reviewer prompt vs generator prompt
        is_reviewer = "Exam Moderation Committee" in prompt or "bloom_alignment_pass" in prompt

        m = re.search(r'"topic"\s*:\s*"([^"]+)"', prompt)
        topic = m.group(1) if m else "generic topic"
        m2 = re.search(r'Bloom\'s level requested:\s*([^\n]+)', prompt) or re.search(r'Bloom\'s level\s*["\']?\s*:\s*["\']?([^"\'\n]+)', prompt)
        bloom = m2.group(1).strip().strip("\"'") if m2 else "Understand"
        m3 = re.search(r"Max marks:\s*(\d+)", prompt) or re.search(r"worth\s*(\d+)\s*marks", prompt)
        marks = int(m3.group(1)) if m3 else 10

        per_step = marks / 3
        step1 = round(per_step, 2)
        step2 = round(per_step, 2)
        step3 = round(marks - step1 - step2, 2)

        if is_reviewer:
            return json.dumps({
                "bloom_alignment_pass": True,
                "bloom_justification": f"The cognitive demand matches {bloom} level appropriately.",
                "ambiguity_issues": [],
                "answer_accuracy_pass": True,
                "marks_sum_valid": True,
                "revision_applied": False,
                "final_output": {
                    "question_text": f"Explain the key concepts of {topic} and demonstrate their application with an example.",
                    "bloom_level_target": bloom,
                    "cognitive_verb_used": "Explain",
                    "answer_key": f"A complete answer should define {topic}, describe its core principles, and provide a concrete worked example illustrating application.",
                    "marking_scheme": [
                        {"step_number": 1, "criterion": "Defines key concepts accurately", "marks": step1},
                        {"step_number": 2, "criterion": "Describes core principles clearly", "marks": step2},
                        {"step_number": 3, "criterion": "Provides a correct worked example", "marks": step3}
                    ],
                    "total_marks": marks
                }
            })

        return json.dumps({
            "question_text": f"Explain the key concepts of {topic} and demonstrate their application with an example.",
            "bloom_level_target": bloom,
            "cognitive_verb_used": "Explain",
            "answer_key": f"A complete answer should define {topic}, describe its core principles, and provide a concrete worked example illustrating application.",
            "marking_scheme": [
                {"step_number": 1, "criterion": "Defines key concepts accurately", "marks": step1},
                {"step_number": 2, "criterion": "Describes core principles clearly", "marks": step2},
                {"step_number": 3, "criterion": "Provides a correct worked example", "marks": step3}
            ],
            "total_marks": marks
        })

    def generate_json(self, prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> Dict[str, Any]:
        return json.loads(self._cached(prompt))

    def generate_text(self, prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> str:
        return self._cached(prompt)


class LLMClientFactory:
    """Factory to build the appropriate client based on env config."""

    @staticmethod
    def create(use_mock: bool = False) -> LLMClient:
        if use_mock:
            return MockClient()
        provider = os.getenv("LLM_PROVIDER", "nvidia").lower()
        model_name = os.getenv("MODEL_NAME", "moonshotai/kimi-k3.1-pro")
        if provider == "openai":
            return OpenAIClient(model_name=model_name)
        elif provider == "google":
            try:
                from google import genai
            except ImportError as exc:
                raise ImportError("google-genai package required for Google provider") from exc
            return _GoogleClient(model_name=model_name)
        elif provider == "anthropic":
            try:
                import anthropic
            except ImportError as exc:
                raise ImportError("anthropic package required for Anthropic provider") from exc
            return _AnthropicClient(model_name=model_name)
        elif provider == "nvidia":
            return _NVIDIAClient(model_name=model_name)
        else:
            raise ValueError(f"Unknown LLM provider: {provider}")


class _GoogleClient(LLMClient):
    def __init__(self, model_name: str = "gemini-1.5-flash", api_key: Optional[str] = None):
        from google import genai
        self.client = genai.Client(api_key=api_key or os.getenv("LLM_API_KEY"))
        self.model_name = model_name

    def generate_json(self, prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> Dict[str, Any]:
        resp = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config={
                "temperature": temperature,
                "max_output_tokens": max_tokens,
                "response_mime_type": "application/json",
            },
        )
        return json.loads(resp.text or "{}")

    def generate_text(self, prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> str:
        resp = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config={"temperature": temperature, "max_output_tokens": max_tokens},
        )
        return resp.text or ""


class _AnthropicClient(LLMClient):
    def __init__(self, model_name: str = "claude-3-haiku-20240307", api_key: Optional[str] = None):
        self.client = anthropic.Anthropic(api_key=api_key or os.getenv("LLM_API_KEY"))
        self.model_name = model_name

    def generate_json(self, prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> Dict[str, Any]:
        resp = self.client.messages.create(
            model=self.model_name,
            temperature=temperature,
            max_tokens=max_tokens,
            system="You output only valid JSON.",
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(block.text for block in resp.content if hasattr(block, "text"))
        return json.loads(text)

    def generate_text(self, prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> str:
        resp = self.client.messages.create(
            model=self.model_name,
            temperature=temperature,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(block.text for block in resp.content if hasattr(block, "text"))


class _NVIDIAClient(LLMClient):
    """NVIDIA NIM / integrate API wrapper via the OpenAI SDK (fast nemotron model)."""

    def __init__(self, model_name: str = "nvidia/nemotron-3.5-lightning-30b-a3b", api_key: Optional[str] = None):
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise ImportError("openai package required for NVIDIA provider") from exc
        self.model_name = model_name
        self.client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=api_key or os.getenv("LLM_API_KEY"),
        )
        self.api_key = self.client.api_key
        if not self.api_key:
            raise ValueError("LLM_API_KEY is required for the NVIDIA provider")

    @staticmethod
    def _extract_json(text: str) -> str:
        """Extract JSON from text that may be wrapped in markdown code fences or extra prose."""
        import re

        text = (text or "").strip()
        m = re.search(r"```(?:json)?\s*\n?(.*?)\n?\s*```", text, re.DOTALL | re.IGNORECASE)
        if m:
            return m.group(1).strip()
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return text[start : end + 1]
        return text

    def generate_json(self, prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> Dict[str, Any]:
        last_exc = None
        for attempt in range(_MAX_RETRIES):
            try:
                resp = self.client.chat.completions.create(
                    model=self.model_name,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    messages=[{"role": "user", "content": prompt}],
                    extra_body={"chat_template_kwargs": {"enable_thinking": False}},
                )
                content = resp.choices[0].message.content or ""
                return json.loads(self._extract_json(content))
            except Exception as exc:  # noqa: BLE001
                last_exc = exc
                if attempt < _MAX_RETRIES - 1:
                    time.sleep(_BACKOFF_BASE ** (attempt + 1))
                    continue
                raise RuntimeError(
                    f"NVIDIA API failed after {_MAX_RETRIES} attempts: {last_exc}"
                ) from last_exc

    def generate_text(self, prompt: str, temperature: float = 0.3, max_tokens: int = 2000) -> str:
        last_exc = None
        for attempt in range(_MAX_RETRIES):
            try:
                resp = self.client.chat.completions.create(
                    model=self.model_name,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    messages=[{"role": "user", "content": prompt}],
                    extra_body={"chat_template_kwargs": {"enable_thinking": False}},
                )
                return resp.choices[0].message.content or ""
            except Exception as exc:  # noqa: BLE001
                last_exc = exc
                if attempt < _MAX_RETRIES - 1:
                    time.sleep(_BACKOFF_BASE ** (attempt + 1))
                    continue
                raise RuntimeError(
                    f"NVIDIA API failed after {_MAX_RETRIES} attempts: {last_exc}"
                ) from last_exc