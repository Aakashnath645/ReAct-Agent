import time
import logging
from google import genai
from google.genai import types
from src.config import AgentConfig, DEFAULT_CONFIG

logger = logging.getLogger(__name__)


class LLMClient:
    """Thin wrapper around the Google Gemini API with retry logic and token tracking."""

    def __init__(self, config: AgentConfig = DEFAULT_CONFIG):
        self.config = config
        config.validate()
        self.client = genai.Client(api_key=config.api_key)
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_calls = 0

    def generate(self, messages: list[dict], system_prompt: str = "") -> str:
        contents = self._build_contents(messages)
        gen_config = types.GenerateContentConfig(
            temperature=self.config.temperature,
            max_output_tokens=self.config.max_output_tokens,
            system_instruction=system_prompt if system_prompt else None,
        )

        response = self._call_with_retry(contents, gen_config)
        self._track_usage(response)
        return response.text or ""

    def _build_contents(self, messages: list[dict]) -> list[types.Content]:
        contents = []
        for msg in messages:
            role = "user" if msg["role"] == "user" else "model"
            contents.append(
                types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=msg["content"])],
                )
            )
        return contents

    def _call_with_retry(
        self,
        contents: list[types.Content],
        config: types.GenerateContentConfig,
        max_retries: int = 3,
    ):
        models_to_try = [self.config.model_name] + self.config.fallback_models

        for model_name in models_to_try:
            for attempt in range(max_retries):
                try:
                    response = self.client.models.generate_content(
                        model=model_name,
                        contents=contents,
                        config=config,
                    )
                    if model_name != self.config.model_name:
                        logger.info(f"Using fallback model: {model_name}")
                    return response
                except Exception as e:
                    error_str = str(e)
                    is_overloaded = "503" in error_str or "UNAVAILABLE" in error_str
                    is_rate_limited = "429" in error_str or "RESOURCE_EXHAUSTED" in error_str

                    if (is_overloaded or is_rate_limited) and attempt == max_retries - 1:
                        logger.warning(
                            f"Model '{model_name}' unavailable after {max_retries} attempts. "
                            f"Trying next model..."
                        )
                        break

                    wait_time = 2 ** (attempt + 1)
                    logger.warning(
                        f"[{model_name}] Attempt {attempt + 1}/{max_retries} failed: {e}. "
                        f"Retrying in {wait_time}s..."
                    )
                    if attempt == max_retries - 1:
                        raise
                    time.sleep(wait_time)

        raise RuntimeError(
            f"All models failed: {models_to_try}. "
            f"The API may be temporarily overloaded. Try again in a few minutes."
        )

    def _track_usage(self, response):
        self.total_calls += 1
        if hasattr(response, "usage_metadata") and response.usage_metadata:
            self.total_input_tokens += getattr(
                response.usage_metadata, "prompt_token_count", 0
            )
            self.total_output_tokens += getattr(
                response.usage_metadata, "candidates_token_count", 0
            )

    def get_usage_summary(self) -> dict:
        return {
            "total_calls": self.total_calls,
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_input_tokens + self.total_output_tokens,
        }
