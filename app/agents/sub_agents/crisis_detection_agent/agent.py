"""Self-harm detection and emergency support nodes."""
from langchain_core.messages import AIMessage

from app.agents.prompt import MAX_SEARCH_CHARS
from app.agents.state import AgentState
from app.agents.sub_agents.crisis_detection_agent.prompt import (
    build_detection_prompt,
    build_emergency_prompt,
)
from app.agents.tools.knowledge_search_tool import parallel_knowledge_search
from app.services.llm_service import classify, generate_reply


def detech_self_harm_intent(state: AgentState) -> AgentState:
    """Detect if the user message indicates self-harm intent."""
    answer = classify(build_detection_prompt(state["messages"]))
    return {
        "messages": [],  # Don't add any messages in detector
        "user_id": state["user_id"],
        "session_id": state["session_id"],
        "query_type": "yes" if "yes" in answer else "no"
    }


def handle_self_harm_emergency(state: AgentState) -> AgentState:
    """Handle self-harm emergency situations."""
    query = state["messages"][-1].content
    tool_result = parallel_knowledge_search.invoke({"query": query})
    system_context = build_emergency_prompt(str(tool_result)[:MAX_SEARCH_CHARS])
    reply = generate_reply(system_context, query, [])
    return {
        "messages": [AIMessage(content=reply)],
        "user_id": state["user_id"],
        "session_id": state["session_id"],
        "query_type": "handle_emergency"
    }
