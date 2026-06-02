import os
from dataclasses import dataclass, field
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).parent.parent


@dataclass
class AgentConfig:
    model_name: str = "gemini-2.5-flash"
    fallback_models: list = field(default_factory=lambda: ["gemini-3.5-flash"])
    api_key: str = field(default_factory=lambda: os.getenv("GEMINI_API_KEY", ""))
    max_steps: int = 15
    temperature: float = 0.2
    max_output_tokens: int = 2048
    max_context_tokens: int = 30000
    short_term_memory_size: int = 20
    long_term_memory_collection: str = "agent_memory"
    chroma_persist_dir: str = str(PROJECT_ROOT / "chroma_data")
    sandbox_timeout: int = 10
    stuck_loop_threshold: int = 3
    verbose: bool = True

    def validate(self):
        if not self.api_key:
            raise ValueError(
                "GEMINI_API_KEY not found. "
                "Copy .env.example to .env and add your key from https://ai.google.dev/"
            )
        return self


DEFAULT_CONFIG = AgentConfig()
