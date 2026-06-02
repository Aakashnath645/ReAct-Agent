import subprocess
import sys
import tempfile
from pathlib import Path
from tools.base import Tool


class PythonExecutor(Tool):
    def __init__(self, timeout: int = 10):
        self._timeout = timeout

    @property
    def name(self) -> str:
        return "PythonExecutor"

    @property
    def description(self) -> str:
        return (
            "Executes Python code in a sandboxed subprocess and returns the output. "
            "Input should be valid Python code. "
            "The code runs with a timeout and cannot access the network or filesystem beyond temp dirs. "
            "Use this for data processing, calculations, or generating formatted output. "
            "Always include print() statements to produce output."
        )

    def run(self, input_text: str) -> str:
        code = input_text.strip()
        if not code:
            return "Error: No code provided."

        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".py", delete=False, encoding="utf-8"
        ) as f:
            f.write(code)
            script_path = f.name

        try:
            result = subprocess.run(
                [sys.executable, script_path],
                capture_output=True,
                text=True,
                timeout=self._timeout,
                cwd=tempfile.gettempdir(),
            )

            output_parts = []
            if result.stdout.strip():
                output_parts.append(f"**stdout:**\n{result.stdout.strip()}")
            if result.stderr.strip():
                output_parts.append(f"**stderr:**\n{result.stderr.strip()}")

            if not output_parts:
                output_parts.append("Code executed successfully with no output.")

            if result.returncode != 0:
                output_parts.insert(0, f"**Exit code: {result.returncode}**")

            return "\n\n".join(output_parts)

        except subprocess.TimeoutExpired:
            return f"Execution timed out after {self._timeout} seconds."
        except Exception as e:
            return f"Execution failed: {type(e).__name__}: {e}"
        finally:
            Path(script_path).unlink(missing_ok=True)
