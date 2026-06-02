import sys
import io
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, str(Path(__file__).parent.parent))

from tools.calculator import Calculator
from tools.web_search import WebSearch
from tools.wikipedia import Wikipedia
from tools.file_reader import FileReader
from tools.registry import ToolRegistry


def test_calculator_basic():
    calc = Calculator()
    assert "6" in calc.run("2 + 4")
    assert "15" in calc.run("3 * 5")
    assert "2.5" in calc.run("5 / 2")
    print("[PASS] Calculator basic operations passed")


def test_calculator_advanced():
    calc = Calculator()
    assert "12.0" in calc.run("sqrt(144)")
    assert "8" in calc.run("2 ** 3")
    result = calc.run("pi")
    assert "3.14" in result
    print("[PASS] Calculator advanced operations passed")


def test_calculator_safety():
    calc = Calculator()
    result = calc.run("__import__('os').system('rm -rf /')")
    assert "error" in result.lower() or "could not" in result.lower()
    print("[PASS] Calculator safety check passed")


def test_calculator_division_by_zero():
    calc = Calculator()
    result = calc.run("1 / 0")
    assert "error" in result.lower()
    print("[PASS] Calculator division by zero handled")


def test_file_reader_not_found():
    reader = FileReader()
    result = reader.run("/nonexistent/path/to/file.txt")
    assert "not found" in result.lower()
    print("[PASS] FileReader not-found handled")


def test_file_reader_unsupported_extension():
    reader = FileReader()
    result = reader.run("test.exe")
    assert "unsupported" in result.lower() or "not found" in result.lower()
    print("[PASS] FileReader unsupported extension handled")


def test_registry_basic():
    registry = ToolRegistry()
    registry.register(Calculator())
    assert registry.get("Calculator") is not None
    assert registry.get("nonexistent") is None
    print("[PASS] Registry basic operations passed")


def test_registry_execute():
    registry = ToolRegistry()
    registry.register(Calculator())
    result = registry.execute("Calculator", "2 + 3")
    assert "5" in result
    print("[PASS] Registry execute passed")


def test_registry_unknown_tool():
    registry = ToolRegistry()
    registry.register(Calculator())
    result = registry.execute("UnknownTool", "test")
    assert "not found" in result.lower()
    print("[PASS] Registry unknown tool handled")


def test_registry_descriptions():
    registry = ToolRegistry()
    registry.register(Calculator())
    registry.register(WebSearch())
    desc = registry.generate_tool_descriptions()
    assert "Calculator" in desc
    assert "WebSearch" in desc
    print("[PASS] Registry descriptions generated")


if __name__ == "__main__":
    test_calculator_basic()
    test_calculator_advanced()
    test_calculator_safety()
    test_calculator_division_by_zero()
    test_file_reader_not_found()
    test_file_reader_unsupported_extension()
    test_registry_basic()
    test_registry_execute()
    test_registry_unknown_tool()
    test_registry_descriptions()
    print("\nAll tool tests passed!")
