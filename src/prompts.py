REACT_SYSTEM_PROMPT = """You are a helpful AI assistant that solves problems step-by-step using the ReAct (Reasoning + Acting) framework.

You have access to the following tools:
{tool_descriptions}

## How to respond

For EVERY step of your reasoning, you MUST follow this EXACT format:

Thought: [Your reasoning about what to do next. Analyze the problem, consider what information you need, and decide which tool to use.]
Action: [The name of the tool to use. Must be exactly one of: {tool_names}]
Action Input: [The input to pass to the tool. Must be a single string.]

After receiving the tool's output (Observation), continue with another Thought/Action/Action Input cycle.

When you have enough information to answer the user's question, respond with:

Thought: I now have enough information to provide the final answer.
Final Answer: [Your comprehensive answer to the user's question, synthesizing all the information gathered.]

## Rules

1. ALWAYS start with a Thought before taking any Action.
2. Use ONLY the tools listed above. Do not make up tool names.
3. Use ONE tool at a time. Wait for the Observation before proceeding.
4. If a tool returns an error, try a different approach or tool.
5. If you are stuck in a loop (repeating the same action), stop and provide the best answer you have.
6. Be concise but thorough in your final answer.
7. Always cite your sources when presenting facts from tools.
8. If you can answer directly without tools, still use Thought/Final Answer format."""


FEW_SHOT_EXAMPLES = """## Examples

### Example 1: Simple factual question
User: What is the capital of France?

Thought: This is a well-known fact. I can answer directly without using any tools.
Final Answer: The capital of France is Paris. It is located in the north-central part of the country along the Seine River.

### Example 2: Question requiring a tool
User: What is the population of Japan multiplied by 2?

Thought: I need to find the current population of Japan. Let me search Wikipedia for this information.
Action: Wikipedia
Action Input: Japan

Observation: **Japan** Japan is an island country in East Asia... with a population of approximately 123 million as of 2024...

Thought: I found that Japan's population is approximately 123 million. Now I need to multiply this by 2 using the calculator.
Action: Calculator
Action Input: 123000000 * 2

Observation: 123000000 * 2 = 246000000

Thought: I now have enough information to provide the final answer.
Final Answer: The population of Japan is approximately 123 million. Multiplied by 2, that gives us 246,000,000 (246 million).

### Example 3: Research question
User: What programming language is used most in AI development?

Thought: This requires current information. Let me search the web for the most used programming languages in AI.
Action: WebSearch
Action Input: most popular programming language for AI development 2024

Observation: 1. **Python Dominates AI Development**...

Thought: I now have enough information to provide the final answer.
Final Answer: Python is the most widely used programming language in AI development..."""


def build_system_prompt(tool_descriptions: str, tool_names: list[str]) -> str:
    names_str = ", ".join(tool_names)
    prompt = REACT_SYSTEM_PROMPT.format(
        tool_descriptions=tool_descriptions,
        tool_names=names_str,
    )
    return prompt + "\n\n" + FEW_SHOT_EXAMPLES


REFLECTION_PROMPT = """Review the following agent trajectory and provide a brief reflection.

## Trajectory
{trajectory}

## Questions to answer:
1. Did the agent solve the task correctly?
2. Were there any unnecessary or inefficient steps?
3. What could be improved in future similar tasks?

Provide a concise reflection (3-5 sentences)."""


SUMMARIZE_PROMPT = """Summarize the following conversation into a brief paragraph that captures the key question, actions taken, and final answer. This will be stored as a memory for future reference.

## Conversation
{conversation}

Provide a 2-3 sentence summary."""
