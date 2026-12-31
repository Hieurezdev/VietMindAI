"""General conversation node."""
from langchain_core.messages import AIMessage

from app.agents.prompt import MAX_DASS21_CHARS
from app.agents.state import AgentState
from app.agents.sub_agents.general_agent.prompt import build_system_prompt
from app.agents.tools.dass21_tool import query_dass21_scores
from app.services.llm_service import generate_reply


def handle_general(state: AgentState) -> AgentState:
    """Handle general conversation with Ami personality."""
    history = state.get("conversation_history", [])
    dass21_data = query_dass21_scores.invoke({"user_id": state["user_id"], "days": 30})
    system_context = build_system_prompt(str(dass21_data)[:MAX_DASS21_CHARS])
    reply = generate_reply(system_context, state["messages"][-1].content, history)
    return {
        "messages": [AIMessage(content=reply)],
        "user_id": state["user_id"],
        "session_id": state["session_id"],
        "query_type": state["query_type"],
        "conversation_history": history
    }
