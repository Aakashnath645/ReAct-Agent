# ReAct Agent Project - Interview Guide

This guide prepares you for technical interviews regarding your "ReAct Agent from Scratch" project. It covers potential architectural, design, and coding questions interviewers might ask.

## 1. Architectural Decisions & "Why Not Framework X?"

**Q: Why did you build this from scratch instead of using LangChain, LangGraph, or AutoGen?**
*   **Your Answer:** "Frameworks are great for rapid prototyping, but they obscure the core mechanics of agentic loops. I wanted to deeply understand the primitive building blocks—how the Thought-Action-Observation loop actually works, how to parse unpredictable LLM text securely, and how to sandbox tool execution. By building it myself, I learned exactly where agent systems fail (like getting stuck in loops or hallucinating tool inputs) and how to handle those edge cases in production."

**Q: Can you explain the architecture of your ReAct Agent?**
*   **Your Answer:** "The system is built around a central `ReActAgent` class that manages the main reasoning loop. It takes a user query, injects it into a strict system prompt, and calls the LLM. An `OutputParser` (using regex) extracts the Thought, Action, and Action Input. The agent then routes the Action to a `ToolRegistry` (a Plugin pattern), which dynamically executes the corresponding tool and returns an Observation. This Observation is fed back into the LLM context until a Final Answer is reached."

## 2. Security & Tool Execution

**Q: How did you implement the Calculator tool securely? Why not just use `eval()`?**
*   **Your Answer:** "Using `eval()` on raw LLM output is a critical security vulnerability (Arbitrary Code Execution). Instead, I used Python's `ast` (Abstract Syntax Tree) module. I parse the mathematical string into an AST and explicitly whitelist only safe mathematical operators (Add, Sub, Mult, Div, Pow). If the LLM tries to execute a system command or import a module within the calculator, the AST parser rejects it."

**Q: How do you handle an LLM requesting a tool that doesn't exist?**
*   **Your Answer:** "The `ToolRegistry` throws a custom exception or returns an Observation stating: 'Tool X not found. Available tools are Y and Z.' This feedback is appended to the message history, allowing the LLM to self-correct and try again in the next loop."

## 3. Resilience and Error Handling

**Q: What happens if the LLM API goes down or hits a rate limit?**
*   **Your Answer:** "I built a resilient LLM wrapper (`LLMClient`). It implements an exponential backoff strategy for network errors. More importantly, it has a multi-model fallback mechanism. If the primary model (e.g., `gemini-2.5-flash`) hits a 429 Rate Limit or a 503 Overloaded error after 3 retries, the system automatically falls back to a secondary model (e.g., `gemini-3.5-flash`) to ensure the task completes."

**Q: Agents are notorious for getting stuck in infinite loops. How did you solve this?**
*   **Your Answer:** "I implemented two safeguards. First, a hard step limit (e.g., maximum 15 steps). Second, a stuck-loop threshold. If the agent repeats the exact same Action and Action Input consecutively (e.g., 3 times), the system detects the loop, halts execution, and forces the agent to synthesize the best possible answer from the information it has already gathered."

## 4. Output Parsing & Prompt Engineering

**Q: LLMs don't always output perfect JSON or text. How do you parse the output?**
*   **Your Answer:** "I used a strict Markdown-like formatting prompt (Thought:, Action:, Action Input:) and wrote a custom regex-based `OutputParser`. Regex is more forgiving than strict JSON parsing because it allows for trailing whitespace, multiline inputs, or missing quotation marks that would otherwise break `json.loads()`."

**Q: What goes into your System Prompt?**
*   **Your Answer:** "The system prompt is the brain. It includes the persona, the strict formatting rules, and dynamically injected descriptions of the available tools. It strictly commands the LLM to only output the specific Action syntax and wait for an Observation, preventing it from hallucinating the tool's response."

## 5. Memory Systems

**Q: Explain the different types of memory in your agent.**
*   **Your Answer:** 
    *   **Short-Term Memory:** A sliding window of the current conversation history (messages array). It ensures the context window doesn't overflow during long reasoning loops.
    *   **Episodic Memory:** Saved as JSON, it records the exact trajectory (Thought-Action-Observation) of past tasks.
    *   **Long-Term Memory:** I integrated `ChromaDB` as a vector store. The agent can embed and retrieve semantic facts across different sessions.

## 6. Self-Reflection

**Q: You mentioned a 'Self-Reflection Engine'. What does that do?**
*   **Your Answer:** "Inspired by the Reflexion paper, I added a post-task evaluation step. After the agent outputs a Final Answer, the entire trajectory is fed back into the LLM with a separate 'Reflection' prompt. The LLM evaluates if the task was solved efficiently and notes any mistakes. This mimics cognitive self-correction and demonstrates an advanced agentic pattern beyond a simple loop."
