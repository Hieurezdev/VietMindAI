"""Knowledge question node."""
from langchain_core.messages import AIMessage

from app.agents.prompt import MAX_DASS21_CHARS, MAX_SEARCH_CHARS
from app.agents.state import AgentState
from app.agents.sub_agents.knowledge_agent.prompt import build_system_prompt
from app.agents.tools.dass21_tool import query_dass21_scores
from app.agents.tools.knowledge_search_tool import parallel_knowledge_search
from app.services.llm_service import generate_reply


def handle_knowledge_search(state: AgentState) -> AgentState:
    """Handle knowledge-based queries with Google and knowledge base search."""
    query = state["messages"][-1].content
    history = state.get("conversation_history", [])
    dass21_data = query_dass21_scores.invoke({"user_id": state["user_id"], "days": 30})
    tool_result = parallel_knowledge_search.invoke({"query": query})
    system_context = build_system_prompt(
        str(tool_result)[:MAX_SEARCH_CHARS], str(dass21_data)[:MAX_DASS21_CHARS]
    )
    reply = generate_reply(system_context, query, history)
    return {
        "messages": [AIMessage(content=reply)],
        "user_id": state["user_id"],
        "session_id": state["session_id"],
        "query_type": state["query_type"],
        "conversation_history": history
    }
