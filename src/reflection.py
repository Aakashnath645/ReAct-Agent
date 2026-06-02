from src.llm import LLMClient
from src.agent import AgentResult
from src.prompts import REFLECTION_PROMPT, SUMMARIZE_PROMPT
from src.config import AgentConfig, DEFAULT_CONFIG


class ReflectionEngine:
    """After completing a task, the agent reviews its own performance.

    This implements the core idea from the Reflexion paper:
    agents that can analyze their own trajectories and learn from mistakes.
    """

    def __init__(self, config: AgentConfig = DEFAULT_CONFIG, llm: LLMClient | None = None):
        self.llm = llm or LLMClient(config)

    def reflect(self, result: AgentResult, trajectory_text: str) -> str:
        prompt = REFLECTION_PROMPT.format(trajectory=trajectory_text)
        messages = [{"role": "user", "content": prompt}]

        try:
            reflection = self.llm.generate(messages=messages)
            return reflection.strip()
        except Exception as e:
            return f"Reflection failed: {e}"

    def summarize_for_memory(self, result: AgentResult, trajectory_text: str) -> str:
        prompt = SUMMARIZE_PROMPT.format(conversation=trajectory_text)
        messages = [{"role": "user", "content": prompt}]

        try:
            summary = self.llm.generate(messages=messages)
            return summary.strip()
        except Exception as e:
            return f"Summary failed: {e}"
