from tools.base import Tool


class ToolRegistry:
    """Central registry for all available tools.

    The agent uses this to discover tools, generate prompt descriptions,
    and dispatch actions to the correct tool by name.
    """

    def __init__(self):
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> "ToolRegistry":
        self._tools[tool.name.lower()] = tool
        return self

    def get(self, name: str) -> Tool | None:
        return self._tools.get(name.lower())

    def list_tools(self) -> list[Tool]:
        return list(self._tools.values())

    def get_tool_names(self) -> list[str]:
        return [t.name for t in self._tools.values()]

    def generate_tool_descriptions(self) -> str:
        lines = []
        for tool in self._tools.values():
            lines.append(f"- **{tool.name}**: {tool.description}")
        return "\n".join(lines)

    def execute(self, tool_name: str, tool_input: str) -> str:
        tool = self.get(tool_name)
        if tool is None:
            available = ", ".join(self.get_tool_names())
            return (
                f"Error: Tool '{tool_name}' not found. "
                f"Available tools: {available}"
            )
        try:
            return tool.run(tool_input)
        except Exception as e:
            return f"Error executing tool '{tool_name}': {type(e).__name__}: {e}"
