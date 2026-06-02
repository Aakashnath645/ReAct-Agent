import sys
import io
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agent import AgentStep, AgentResult


def test_agent_step_creation():
    step = AgentStep(
        step_number=1,
        thought="I need to search",
        action="WebSearch",
        action_input="Python",
        observation="Python is a language...",
    )
    assert step.step_number == 1
    assert step.action == "WebSearch"
    assert not step.is_final
    print("[PASS] AgentStep creation passed")


def test_agent_result_creation():
    result = AgentResult(query="test", answer="42")
    assert result.query == "test"
    assert result.answer == "42"
    assert result.success is True
    assert result.steps == []
    print("[PASS] AgentResult creation passed")


def test_final_step():
    step = AgentStep(
        step_number=1,
        thought="I know the answer",
        is_final=True,
        final_answer="The answer is 42",
    )
    assert step.is_final is True
    assert step.final_answer == "The answer is 42"
    print("[PASS] Final step creation passed")


if __name__ == "__main__":
    test_agent_step_creation()
    test_agent_result_creation()
    test_final_step()
    print("\nAll agent tests passed!")
