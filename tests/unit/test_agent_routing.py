"""Routing behavior of the agent graph, with the LLM and data lookups faked."""
import unittest
from unittest.mock import MagicMock, patch

from langchain_core.messages import AIMessage, HumanMessage

from app.agents.agent import agent

AGENTS = "app.agents.sub_agents"


class AgentRoutingTest(unittest.TestCase):
    def run_agent(self, labels: list[str]) -> tuple[dict, MagicMock]:
        """Run the graph with the given detector/router labels."""
        answers = iter(labels)
        reply = MagicMock(return_value="reply")
        lookup = MagicMock()
        lookup.invoke.return_value = {}
        with (
            patch(f"{AGENTS}.crisis_detection_agent.agent.classify", lambda _: next(answers)),
            patch("app.agents.agent.classify", lambda _: next(answers)),
            patch(f"{AGENTS}.crisis_detection_agent.agent.generate_reply", reply),
            patch(f"{AGENTS}.exercise_agent.agent.generate_reply", reply),
            patch(f"{AGENTS}.knowledge_agent.agent.generate_reply", reply),
            patch(f"{AGENTS}.general_agent.agent.generate_reply", reply),
            patch(f"{AGENTS}.crisis_detection_agent.agent.parallel_knowledge_search", lookup),
            patch(f"{AGENTS}.exercise_agent.agent.parallel_knowledge_search", lookup),
            patch(f"{AGENTS}.knowledge_agent.agent.parallel_knowledge_search", lookup),
            patch(f"{AGENTS}.exercise_agent.agent.query_dass21_scores", lookup),
            patch(f"{AGENTS}.knowledge_agent.agent.query_dass21_scores", lookup),
            patch(f"{AGENTS}.general_agent.agent.query_dass21_scores", lookup),
        ):
            result = agent.invoke({
                "messages": [HumanMessage(content="hi")],
                "user_id": "u",
                "session_id": "s",
                "query_type": "",
                "conversation_history": [AIMessage(content="before")],
            })
        return result, reply

    def test_self_harm_skips_router_and_uses_emergency_prompt(self) -> None:
        # A second classify call would raise StopIteration.
        result, reply = self.run_agent(["yes, có dấu hiệu"])
        self.assertEqual(result["query_type"], "handle_emergency")
        self.assertIn("1800 599 199", reply.call_args.args[0])

    def test_routes(self) -> None:
        for label, expected in [
            ("knowledge_search", "knowledge_search"),
            ("excercise_search", "excercise_search"),
            ("general", "general"),
            ("unrecognized", "general"),
        ]:
            with self.subTest(label=label):
                result, _ = self.run_agent(["no", label])
                self.assertEqual(result["query_type"], expected)
                self.assertEqual(result["messages"][-1].content, "reply")


if __name__ == "__main__":
    unittest.main()
