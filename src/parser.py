import re
from dataclasses import dataclass


@dataclass
class ParsedAction:
    thought: str
    action: str
    action_input: str


@dataclass
class ParsedFinalAnswer:
    thought: str
    answer: str


class OutputParser:
    """Parses the LLM's text output into structured Thought/Action/Observation triples.

    Handles the messy reality of LLM outputs — they don't always follow
    the format perfectly, so we need robust regex patterns and fallbacks.
    """

    ACTION_PATTERN = re.compile(
        r"Thought:\s*(.+?)(?:\n+)Action:\s*(.+?)(?:\n+)Action Input:\s*(.+)",
        re.DOTALL | re.IGNORECASE,
    )

    FINAL_ANSWER_PATTERN = re.compile(
        r"Thought:\s*(.+?)(?:\n+)Final Answer:\s*(.+)",
        re.DOTALL | re.IGNORECASE,
    )

    FINAL_ANSWER_SIMPLE = re.compile(
        r"Final Answer:\s*(.+)",
        re.DOTALL | re.IGNORECASE,
    )

    def parse(self, text: str) -> ParsedAction | ParsedFinalAnswer | None:
        text = text.strip()

        final = self._try_parse_final_answer(text)
        if final:
            return final

        action = self._try_parse_action(text)
        if action:
            return action

        return None

    def _try_parse_final_answer(self, text: str) -> ParsedFinalAnswer | None:
        match = self.FINAL_ANSWER_PATTERN.search(text)
        if match:
            return ParsedFinalAnswer(
                thought=match.group(1).strip(),
                answer=match.group(2).strip(),
            )

        match = self.FINAL_ANSWER_SIMPLE.search(text)
        if match:
            return ParsedFinalAnswer(
                thought="",
                answer=match.group(1).strip(),
            )

        return None

    def _try_parse_action(self, text: str) -> ParsedAction | None:
        match = self.ACTION_PATTERN.search(text)
        if match:
            action_input = match.group(3).strip()
            if "\n" in action_input:
                lines = action_input.split("\n")
                clean_lines = []
                for line in lines:
                    if re.match(r"^(Thought|Action|Observation|Final Answer):", line, re.IGNORECASE):
                        break
                    clean_lines.append(line)
                action_input = "\n".join(clean_lines).strip()

            return ParsedAction(
                thought=match.group(1).strip(),
                action=match.group(2).strip(),
                action_input=action_input,
            )

        return None

    def is_final_answer(self, result) -> bool:
        return isinstance(result, ParsedFinalAnswer)

    def format_observation(self, tool_name: str, result: str) -> str:
        return f"Observation: [{tool_name}] {result}"
