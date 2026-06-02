import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from src.config import AgentConfig
from src.agent import ReActAgent, AgentResult
from src.reflection import ReflectionEngine
from tools.registry import ToolRegistry
from tools.calculator import Calculator
from tools.web_search import WebSearch
from tools.wikipedia import Wikipedia
from tools.file_reader import FileReader
from tools.python_executor import PythonExecutor


st.set_page_config(
    page_title="ReAct Agent",
    page_icon="🧠",
    layout="wide",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .main-header {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
        padding: 2rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        text-align: center;
    }

    .main-header h1 {
        color: #ffffff;
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
    }

    .main-header p {
        color: #a0a0c0;
        font-size: 1.1rem;
        margin-top: 0.5rem;
    }

    .thought-box {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border-left: 4px solid #00d2ff;
        padding: 1rem 1.5rem;
        border-radius: 0 12px 12px 0;
        margin: 0.5rem 0;
        color: #e0e0e0;
    }

    .action-box {
        background: linear-gradient(135deg, #1a1a2e 0%, #2d1b3d 100%);
        border-left: 4px solid #ffd700;
        padding: 1rem 1.5rem;
        border-radius: 0 12px 12px 0;
        margin: 0.5rem 0;
        color: #e0e0e0;
    }

    .observation-box {
        background: linear-gradient(135deg, #1a1a2e 0%, #1b2d3d 100%);
        border-left: 4px solid #b24bf3;
        padding: 1rem 1.5rem;
        border-radius: 0 12px 12px 0;
        margin: 0.5rem 0;
        color: #e0e0e0;
        max-height: 300px;
        overflow-y: auto;
    }

    .answer-box {
        background: linear-gradient(135deg, #0d3b0d 0%, #1a4a1a 100%);
        border-left: 4px solid #00ff88;
        padding: 1.5rem;
        border-radius: 0 12px 12px 0;
        margin: 1rem 0;
        color: #e0e0e0;
        font-size: 1.05rem;
    }

    .reflection-box {
        background: linear-gradient(135deg, #1a1a2e 0%, #1b2d4d 100%);
        border-left: 4px solid #4da6ff;
        padding: 1rem 1.5rem;
        border-radius: 0 12px 12px 0;
        margin: 0.5rem 0;
        color: #c0c0e0;
        font-style: italic;
    }

    .stats-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #24243e 100%);
        padding: 1rem;
        border-radius: 12px;
        text-align: center;
        border: 1px solid #333366;
    }

    .stats-card h3 {
        color: #a0a0c0;
        font-size: 0.85rem;
        font-weight: 500;
        margin: 0 0 0.3rem 0;
    }

    .stats-card p {
        color: #00d2ff;
        font-size: 1.5rem;
        font-weight: 700;
        margin: 0;
    }

    .stTextInput > div > div > input {
        border-radius: 12px;
        border: 2px solid #333366;
        background: #1a1a2e;
        color: #e0e0e0;
        padding: 0.75rem 1rem;
        font-size: 1rem;
    }

    .stTextInput > div > div > input:focus {
        border-color: #00d2ff;
        box-shadow: 0 0 0 2px rgba(0, 210, 255, 0.2);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_agent():
    config = AgentConfig()
    config.validate()

    registry = ToolRegistry()
    registry.register(Calculator())
    registry.register(WebSearch())
    registry.register(Wikipedia())
    registry.register(FileReader())
    registry.register(PythonExecutor(timeout=config.sandbox_timeout))

    agent = ReActAgent(tool_registry=registry, config=config)
    reflection_engine = ReflectionEngine(config=config, llm=agent.llm)
    return agent, reflection_engine


def render_header():
    st.markdown(
        """
        <div class="main-header">
            <h1>🧠 ReAct Agent</h1>
            <p>Reasoning + Acting — Built From Scratch, No Frameworks</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_step(step, idx):
    if step.is_final:
        st.markdown(
            f'<div class="answer-box"><strong>✅ Final Answer</strong><br><br>{step.final_answer}</div>',
            unsafe_allow_html=True,
        )
        return

    with st.expander(f"Step {step.step_number}: {step.action or 'Thinking'}", expanded=(idx < 3)):
        st.markdown(
            f'<div class="thought-box"><strong>💭 Thought</strong><br>{step.thought}</div>',
            unsafe_allow_html=True,
        )

        if step.action:
            st.markdown(
                f'<div class="action-box"><strong>⚡ Action:</strong> {step.action}<br>'
                f'<strong>Input:</strong> {step.action_input}</div>',
                unsafe_allow_html=True,
            )

        if step.observation:
            obs = step.observation[:1000]
            if len(step.observation) > 1000:
                obs += "\n\n... (truncated)"
            st.markdown(
                f'<div class="observation-box"><strong>👁️ Observation</strong><br><pre>{obs}</pre></div>',
                unsafe_allow_html=True,
            )


def render_stats(result: AgentResult):
    cols = st.columns(4)
    stats = [
        ("Steps", str(result.total_steps)),
        ("API Calls", str(result.usage.get("total_calls", 0))),
        ("Input Tokens", str(result.usage.get("total_input_tokens", 0))),
        ("Output Tokens", str(result.usage.get("total_output_tokens", 0))),
    ]
    for col, (label, value) in zip(cols, stats):
        col.markdown(
            f'<div class="stats-card"><h3>{label}</h3><p>{value}</p></div>',
            unsafe_allow_html=True,
        )


def main():
    render_header()

    try:
        agent, reflection_engine = get_agent()
    except ValueError as e:
        st.error(f"Setup Error: {e}")
        st.info(
            "1. Copy `.env.example` to `.env`\n"
            "2. Add your Gemini API key from https://ai.google.dev/"
        )
        return

    if "history" not in st.session_state:
        st.session_state.history = []

    with st.sidebar:
        st.markdown("### ⚙️ Agent Info")
        st.markdown(f"**Model:** {agent.config.model_name}")
        st.markdown(f"**Max Steps:** {agent.config.max_steps}")
        st.markdown(f"**Tools:** {', '.join(agent.tools.get_tool_names())}")
        st.divider()
        st.markdown("### 📚 What is ReAct?")
        st.markdown(
            "ReAct (Reasoning + Acting) is an agent pattern where the LLM "
            "alternates between **thinking** about what to do and **acting** "
            "by calling tools. Each tool result is **observed** and fed back "
            "to the LLM for the next reasoning step."
        )
        st.divider()
        if st.button("🗑️ Clear History"):
            st.session_state.history = []
            st.rerun()

    query = st.chat_input("Ask me anything... (e.g., 'What is the GDP of India divided by its population?')")

    for past in st.session_state.history:
        with st.chat_message("user"):
            st.write(past["query"])
        with st.chat_message("assistant"):
            for i, step in enumerate(past["result"].steps):
                render_step(step, i)
            render_stats(past["result"])

    if query:
        with st.chat_message("user"):
            st.write(query)

        with st.chat_message("assistant"):
            with st.spinner("Agent is reasoning..."):
                result = agent.run(query)

            for i, step in enumerate(result.steps):
                render_step(step, i)

            render_stats(result)

            try:
                trajectory = agent.get_trajectory_text(result)
                reflection = reflection_engine.reflect(result, trajectory)
                st.markdown(
                    f'<div class="reflection-box"><strong>🪞 Self-Reflection</strong><br>{reflection}</div>',
                    unsafe_allow_html=True,
                )
            except Exception:
                pass

        st.session_state.history.append({"query": query, "result": result})


if __name__ == "__main__":
    main()
