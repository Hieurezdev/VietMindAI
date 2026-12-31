"""LangGraph agent: self-harm check first, then intent routing to a sub-agent."""
import asyncio
from typing import Optional

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.graph import END, StateGraph

from app.agents.prompt import build_routing_prompt
from app.agents.state import AgentState
from app.agents.sub_agents.crisis_detection_agent.agent import (
    detech_self_harm_intent,
    handle_self_harm_emergency,
)
from app.agents.sub_agents.exercise_agent.agent import handle_excercise_search
from app.agents.sub_agents.general_agent.agent import handle_general
from app.agents.sub_agents.knowledge_agent.agent import handle_knowledge_search
from app.services.llm_service import classify
from app.services.memory_service import memory_manager


def route_query(state: AgentState) -> AgentState:
    """
    Route the query to appropriate tool based on user intent.

    Returns updated state with query_type set.
    """
    messages = state["messages"]
    last_message = messages[-1].content.lower() if messages else ""
    route = classify(build_routing_prompt(last_message))

    # Ensure route is valid
    if route not in ["knowledge_search", "general", "excercise_search"]:
        route = "general"  # Default to general if unclear

    return {
        "messages": [],  # Don't add any messages in router
        "user_id": state["user_id"],
        "session_id": state["session_id"],
        "query_type": route,
        "conversation_history": state.get("conversation_history", [])
    }


def create_agent_graph():
    """Create the LangGraph agent with routing."""

    # Create the graph
    workflow = StateGraph(AgentState)

    # Add nodes (removed dass21_handler as DASS21 is now queried in all handlers)
    workflow.add_node("self_harm_detector", detech_self_harm_intent)
    workflow.add_node("handle_emergency", handle_self_harm_emergency)
    workflow.add_node("router", route_query)
    workflow.add_node("excercise_handle", handle_excercise_search)
    workflow.add_node("knowledge_handler", handle_knowledge_search)
    workflow.add_node("general_handler", handle_general)

    # Add edges
    workflow.set_entry_point("self_harm_detector")
    workflow.add_conditional_edges(
        "self_harm_detector",
        lambda state: state["query_type"],
        {
            "yes": "handle_emergency",
            "no": "router"
        }   
    )
    # Conditional routing based on query type
    workflow.add_conditional_edges(
        "router",
        lambda state: state["query_type"],
        {
            "knowledge_search": "knowledge_handler",
            "general": "general_handler",
            "excercise_search": "excercise_handle"
        }
    )

    # All handlers end the conversation
    workflow.add_edge("knowledge_handler", END)
    workflow.add_edge("excercise_handle", END)
    workflow.add_edge("general_handler", END)
    workflow.add_edge("handle_emergency", END)

    return workflow.compile()


# Create the agent instance
agent = create_agent_graph()


async def process_message(
    message: str,
    user_id: str = "default_user",
    session_id: Optional[str] = None
) -> tuple[str, str, str]:
    """
    Process a user message through the agent with conversation memory.

    Args:
        message: User's message
        user_id: User identifier
        session_id: Optional session ID for conversation continuity

    Returns:
        Tuple of (response, session_id, query_type)
    """
    # Get or create session
    active_session_id = await memory_manager.get_or_create_session(user_id, session_id)

    # Retrieve conversation history (short-term memory)
    conversation_history = await memory_manager.get_conversation_history(active_session_id)

    # Save user message to database
    await memory_manager.add_message(
        session_id=active_session_id,
        user_id=user_id,
        role="user",
        content=message
    )

    # Create initial state with conversation history
    initial_state = {
        "messages": [HumanMessage(content=message)],
        "user_id": user_id,
        "session_id": active_session_id,
        "query_type": "",
        "conversation_history": conversation_history
    }

    # The graph makes blocking LLM and database calls, so keep it off the event loop
    result = await asyncio.to_thread(agent.invoke, initial_state)

    # Extract the last AI message
    ai_messages = [msg for msg in result["messages"] if isinstance(msg, AIMessage)]
    if not ai_messages:
        return "I'm sorry, I couldn't process your message. Please try again.", active_session_id, "error"

    response_content = ai_messages[-1].content
    query_type = result.get("query_type", "general")

    # Save assistant message to database
    await memory_manager.add_message(
        session_id=active_session_id,
        user_id=user_id,
        role="assistant",
        content=response_content,
        query_type=query_type
    )

    return response_content, active_session_id, query_type
