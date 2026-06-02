from abc import ABC, abstractmethod


class Tool(ABC):
    """Abstract base class that every tool must implement.

    Each tool has a name, a description (which the LLM reads to decide
    when to use it), and a run method that executes the tool logic.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        ...

    @property
    @abstractmethod
    def description(self) -> str:
        ...

    @abstractmethod
    def run(self, input_text: str) -> str:
        ...

    def __repr__(self) -> str:
        return f"Tool(name={self.name!r})"
