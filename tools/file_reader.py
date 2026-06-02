from pathlib import Path
from tools.base import Tool


class FileReader(Tool):
    ALLOWED_EXTENSIONS = {
        ".txt", ".md", ".py", ".json", ".csv", ".yaml", ".yml",
        ".toml", ".cfg", ".ini", ".log", ".html", ".css", ".js",
        ".xml", ".sql", ".sh", ".bat", ".env",
    }
    MAX_FILE_SIZE = 50_000

    def __init__(self, sandbox_dir: str | None = None):
        self._sandbox_dir = Path(sandbox_dir).resolve() if sandbox_dir else None

    @property
    def name(self) -> str:
        return "FileReader"

    @property
    def description(self) -> str:
        return (
            "Reads the contents of a local text file. "
            "Input should be an absolute or relative file path. "
            "Supports: .txt, .md, .py, .json, .csv, .yaml, .html, .css, .js, and more. "
            "Use this when you need to examine the contents of a file."
        )

    def run(self, input_text: str) -> str:
        file_path = Path(input_text.strip()).resolve()

        if self._sandbox_dir and not self._is_within_sandbox(file_path):
            return f"Access denied: '{file_path}' is outside the allowed directory."

        if not file_path.exists():
            return f"File not found: '{file_path}'"

        if not file_path.is_file():
            return f"Not a file: '{file_path}'"

        if file_path.suffix.lower() not in self.ALLOWED_EXTENSIONS:
            return (
                f"Unsupported file type: '{file_path.suffix}'. "
                f"Allowed: {', '.join(sorted(self.ALLOWED_EXTENSIONS))}"
            )

        if file_path.stat().st_size > self.MAX_FILE_SIZE:
            return f"File too large: {file_path.stat().st_size} bytes (max {self.MAX_FILE_SIZE})."

        try:
            content = file_path.read_text(encoding="utf-8")
            lines = content.split("\n")
            line_count = len(lines)
            return f"**File: {file_path.name}** ({line_count} lines)\n\n{content}"
        except Exception as e:
            return f"Error reading file: {type(e).__name__}: {e}"

    def _is_within_sandbox(self, path: Path) -> bool:
        try:
            path.relative_to(self._sandbox_dir)
            return True
        except ValueError:
            return False
