# ReAct Agent from Scratch

This repository contains a full-scale AI agent built entirely from scratch in Python, implementing the ReAct (Reasoning and Acting) framework without the use of external agentic frameworks like LangChain or LangGraph.

## Why I Built This

I built this project to deeply understand how agentic AI systems work under the hood. Frameworks often hide the internal mechanics of how an LLM decides what actions to take and how it interacts with the environment. By writing the reasoning loop, tool registry, memory systems, and prompt engineering from the ground up, I gained practical experience in designing robust AI architectures, handling unpredictable LLM outputs, and managing tool execution safely. This project serves as a comprehensive portfolio piece demonstrating core agentic AI fundamentals.

## Key Observations

- The ReAct Loop: Implementing the Thought-Action-Observation cycle revealed how critical prompt engineering is. The system prompt must tightly constrain the LLM to follow the exact format; otherwise, parsing the generated text becomes highly unpredictable.
- Tool Abstraction and Safety: I observed that executing code or arbitrary inputs (like a calculator) requires strict sandboxing. Instead of using unsafe functions, I implemented an Abstract Syntax Tree (AST) parser to whitelist specific mathematical operations, ensuring production-grade safety.
- Robust Output Parsing: LLMs do not always follow structural instructions perfectly. Building a resilient regex-based output parser was necessary to handle variations in whitespace, multiline inputs, and missing keywords gracefully.
- Cognitive Memory: To make the agent capable of retaining context, I implemented three tiers of memory: short-term (sliding window), long-term (ChromaDB vector store), and episodic (JSON task history).
- System Resilience: LLM APIs can fail, experience high demand, or hit rate limits. I implemented an exponential backoff retry mechanism with automatic model fallback to ensure the agent remains stable.
- Stuck-Loop Prevention: I observed that agents can sometimes get stuck trying the same failing tool repeatedly. I added a stuck-loop detection mechanism that forces the agent to yield its best answer instead of burning through tokens in an infinite loop.

## Included Tools

- Web Search: Free search integration via DuckDuckGo.
- Calculator: Safe, AST-parsed mathematical evaluation.
- Wikipedia: Direct REST API integration for factual summaries.
- File Reader: Sandboxed local file reading with size and extension limits.
- Python Executor: Sandboxed subprocess execution for Python code.

## Quick Start

1. Clone the repository and install dependencies:
   pip install -r requirements.txt

2. Copy the environment variables template and add your Gemini API key:
   copy .env.example .env

3. Run the interactive Terminal UI:
   python demo/cli.py

4. Or run the Streamlit Web UI:
   python -m streamlit run demo/streamlit_app.py
