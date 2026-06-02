import sys
import io
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.parser import OutputParser, ParsedAction, ParsedFinalAnswer


def test_parse_action():
    parser = OutputParser()
    text = """Thought: I need to search for information about Python.
Action: WebSearch
Action Input: Python programming language"""
    result = parser.parse(text)
    assert isinstance(result, ParsedAction)
    assert result.action == "WebSearch"
    assert result.action_input == "Python programming language"
    print("[PASS] Parse action passed")


def test_parse_final_answer():
    parser = OutputParser()
    text = """Thought: I now have enough information.
Final Answer: Python is a high-level programming language."""
    result = parser.parse(text)
    assert isinstance(result, ParsedFinalAnswer)
    assert "Python" in result.answer
    print("[PASS] Parse final answer passed")


def test_parse_final_answer_without_thought():
    parser = OutputParser()
    text = """Final Answer: The answer is 42."""
    result = parser.parse(text)
    assert isinstance(result, ParsedFinalAnswer)
    assert "42" in result.answer
    print("[PASS] Parse final answer without thought passed")


def test_parse_malformed_output():
    parser = OutputParser()
    text = "Just some random text without any structure."
    result = parser.parse(text)
    assert result is None
    print("[PASS] Parse malformed output returned None")


def test_parse_multiline_action_input():
    parser = OutputParser()
    text = """Thought: I need to run some code.
Action: PythonExecutor
Action Input: for i in range(5):
    print(i)"""
    result = parser.parse(text)
    assert isinstance(result, ParsedAction)
    assert result.action == "PythonExecutor"
    assert "for i in range" in result.action_input
    print("[PASS] Parse multiline action input passed")


def test_is_final_answer():
    parser = OutputParser()
    final = ParsedFinalAnswer(thought="done", answer="42")
    action = ParsedAction(thought="thinking", action="Search", action_input="query")
    assert parser.is_final_answer(final) is True
    assert parser.is_final_answer(action) is False
    print("[PASS] is_final_answer check passed")


def test_format_observation():
    parser = OutputParser()
    obs = parser.format_observation("Calculator", "2 + 2 = 4")
    assert "Calculator" in obs
    assert "2 + 2 = 4" in obs
    print("[PASS] format_observation passed")


if __name__ == "__main__":
    test_parse_action()
    test_parse_final_answer()
    test_parse_final_answer_without_thought()
    test_parse_malformed_output()
    test_parse_multiline_action_input()
    test_is_final_answer()
    test_format_observation()
    print("\nAll parser tests passed!")
