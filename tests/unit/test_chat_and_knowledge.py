"""Behavior at the boundaries between the API, the agent, and external services."""
import asyncio
import threading
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from langchain_core.messages import AIMessage, HumanMessage

from app.agents import agent as agent_module
from app.agents.sub_agents.crisis_detection_agent import agent as crisis
from app.agents.tools import google_search_tool, knowledge_search_tool
from app.api.routers import knowledge
from app.api.schemas.knowledge import KnowledgeCreateRequest


class ChatAndKnowledgeTest(unittest.TestCase):
    def test_created_document_has_embedding(self) -> None:
        db = MagicMock()
        db.knowledge_base.insert_one = AsyncMock()
        request = KnowledgeCreateRequest(title="t", content="c", category="k", source="s")
        with (
            patch.object(knowledge, "async_db", db),
            patch.object(knowledge, "get_document_embedding", return_value=[1.0]),
        ):
            asyncio.run(knowledge.create_knowledge(request))
        self.assertEqual(db.knowledge_base.insert_one.call_args.args[0]["embedding"], [1.0])

    def test_event_loop_stays_free_while_agent_runs(self) -> None:
        released = threading.Event()

        def blocking_invoke(_: dict) -> dict:
            # Only succeeds if the event loop can still run release().
            self.assertTrue(released.wait(timeout=2))
            return {"messages": [AIMessage(content="reply")], "query_type": "general"}

        async def release() -> None:
            released.set()

        async def scenario() -> tuple[str, str, str]:
            chat = asyncio.create_task(agent_module.process_message("hi", "u"))
            await asyncio.sleep(0.05)
            await release()
            return await chat

        memory = MagicMock(
            get_or_create_session=AsyncMock(return_value="s"),
            get_conversation_history=AsyncMock(return_value=[]),
            add_message=AsyncMock(),
        )
        with (
            patch.object(agent_module, "memory_manager", memory),
            patch.object(agent_module, "agent", MagicMock(invoke=blocking_invoke)),
        ):
            self.assertEqual(asyncio.run(scenario()), ("reply", "s", "general"))

    def test_long_search_results_do_not_cut_emergency_instructions(self) -> None:
        search = MagicMock()
        search.invoke.return_value = {"knowledge_base_results": ["x" * 50_000]}
        state = {"messages": [HumanMessage(content="hi")], "user_id": "u", "session_id": "s"}
        with (
            patch.object(crisis, "parallel_knowledge_search", search),
            patch.object(crisis, "generate_reply", return_value="reply") as reply,
        ):
            crisis.handle_self_harm_emergency(state)
        prompt = reply.call_args.args[0]
        self.assertTrue(prompt.endswith("SỐ ĐIỆN THOẠI KHẨN CẤP."))
        self.assertLess(len(prompt), 7000)

    def test_vector_search_drops_embeddings(self) -> None:
        db = MagicMock()
        db.knowledge_base.aggregate.return_value = []
        with (
            patch.object(knowledge_search_tool, "sync_db", db),
            patch.object(knowledge_search_tool, "get_embedding", return_value=[1.0]),
        ):
            knowledge_search_tool.search_knowledge_base.invoke({"query": "q"})
        self.assertIn({"$unset": "embedding"}, db.knowledge_base.aggregate.call_args.args[0])

    def test_google_error_does_not_expose_api_key(self) -> None:
        settings = MagicMock(google_api_key="secret-key", google_search_engine_id="cx")
        with (
            patch.object(google_search_tool, "get_settings", return_value=settings),
            patch.object(google_search_tool, "build", side_effect=RuntimeError("url?key=secret-key")),
            self.assertLogs(google_search_tool.logger) as logs,
        ):
            result = google_search_tool.google_search.invoke({"query": "q"})
        self.assertNotIn("secret-key", str(result) + str(logs.output))


if __name__ == "__main__":
    unittest.main()
