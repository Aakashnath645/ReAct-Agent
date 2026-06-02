import logging
from dataclasses import dataclass, field
from src.config import AgentConfig, DEFAULT_CONFIG
from src.llm import LLMClient
from src.parser import OutputParser, ParsedAction, ParsedFinalAnswer
from src.prompts import build_system_prompt
from tools.registry import ToolRegistry

logger = logging.getLogger(__name__)


@dataclass
class AgentStep:
    step_number: int
    thought: str
    action: str = ""
    action_input: str = ""
    observation: str = ""
    is_final: bool = False
    final_answer: str = ""


@dataclass
class AgentResult:
    query: str
    answer: str
    steps: list[AgentStep] = field(default_factory=list)
    total_steps: int = 0
    success: bool = True
    error: str = ""
    usage: dict = field(default_factory=dict)


class ReActAgent:
    """The core ReAct agent — implements the Thought → Action → Observation loop.

    This is the heart of the project. It takes a user query, reasons about it
    step by step, uses tools to gather information, and produces a final answer.
    """

    def __init__(
        self,
        tool_registry: ToolRegistry,
        config: AgentConfig = DEFAULT_CONFIG,
        llm: LLMClient | None = None,
    ):
        self.config = config
        self.tools = tool_registry
        self.llm = llm or LLMClient(config)
        self.parser = OutputParser()
        self._system_prompt = build_system_prompt(
            tool_descriptions=self.tools.generate_tool_descriptions(),
            tool_names=self.tools.get_tool_names(),
        )

    def run(self, query: str, on_step: callable = None) -> AgentResult:
        result = AgentResult(query=query, answer="")
        messages = [{"role": "user", "content": query}]
        action_history = []

        for step_num in range(1, self.config.max_steps + 1):
            llm_output = self.llm.generate(
                messages=messages,
                system_prompt=self._system_prompt,
            )

            parsed = self.parser.parse(llm_output)

            if parsed is None:
                step = AgentStep(
                    step_number=step_num,
                    thought=llm_output[:500],
                    is_final=True,
                    final_answer=llm_output,
                )
                result.steps.append(step)
                result.answer = llm_output
                break

            if self.parser.is_final_answer(parsed):
                parsed: ParsedFinalAnswer
                step = AgentStep(
                    step_number=step_num,
                    thought=parsed.thought,
                    is_final=True,
                    final_answer=parsed.answer,
                )
                result.steps.append(step)
                result.answer = parsed.answer

                if on_step:
                    on_step(step)
                break

            parsed: ParsedAction

            if self._is_stuck(action_history, parsed.action, parsed.action_input):
                stuck_msg = (
                    "I notice I'm repeating the same action. "
                    "Let me provide the best answer I have so far."
                )
                messages.append({"role": "model", "content": llm_output})
                messages.append({
                    "role": "user",
                    "content": (
                        f"Observation: You are stuck in a loop — you've tried "
                        f"'{parsed.action}' with the same input multiple times. "
                        f"Please provide your Final Answer now with whatever "
                        f"information you have gathered so far."
                    ),
                })

                step = AgentStep(
                    step_number=step_num,
                    thought=parsed.thought + f"\n[STUCK LOOP DETECTED]",
                    action=parsed.action,
                    action_input=parsed.action_input,
                    observation="Stuck loop detected — agent prompted to finalize.",
                )
                result.steps.append(step)

                if on_step:
                    on_step(step)
                continue

            observation = self.tools.execute(parsed.action, parsed.action_input)

            step = AgentStep(
                step_number=step_num,
                thought=parsed.thought,
                action=parsed.action,
                action_input=parsed.action_input,
                observation=observation,
            )
            result.steps.append(step)

            if on_step:
                on_step(step)

            action_history.append((parsed.action, parsed.action_input))

            observation_text = self.parser.format_observation(parsed.action, observation)
            messages.append({"role": "model", "content": llm_output})
            messages.append({"role": "user", "content": observation_text})

        else:
            result.answer = (
                "I reached the maximum number of reasoning steps. "
                "Here's what I found so far:\n\n"
                + self._summarize_findings(result.steps)
            )
            result.success = False
            result.error = "Max steps reached"

        result.total_steps = len(result.steps)
        result.usage = self.llm.get_usage_summary()
        return result

    def _is_stuck(
        self,
        history: list[tuple[str, str]],
        current_action: str,
        current_input: str,
    ) -> bool:
        if len(history) < self.config.stuck_loop_threshold:
            return False

        recent = history[-self.config.stuck_loop_threshold:]
        return all(
            action == current_action and inp == current_input
            for action, inp in recent
        )

    def _summarize_findings(self, steps: list[AgentStep]) -> str:
        findings = []
        for step in steps:
            if step.observation and not step.is_final:
                findings.append(
                    f"- Used {step.action}: {step.observation[:200]}..."
                    if len(step.observation) > 200
                    else f"- Used {step.action}: {step.observation}"
                )
        return "\n".join(findings) if findings else "No findings gathered."

    def get_trajectory_text(self, result: AgentResult) -> str:
        lines = [f"Query: {result.query}\n"]
        for step in result.steps:
            lines.append(f"--- Step {step.step_number} ---")
            lines.append(f"Thought: {step.thought}")
            if step.action:
                lines.append(f"Action: {step.action}")
                lines.append(f"Action Input: {step.action_input}")
                lines.append(f"Observation: {step.observation}")
            if step.is_final:
                lines.append(f"Final Answer: {step.final_answer}")
            lines.append("")
        return "\n".join(lines)
