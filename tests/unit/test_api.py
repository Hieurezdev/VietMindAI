"""The public endpoints clients depend on."""
import unittest

from app.main import app


class ApiContractTest(unittest.TestCase):
    def test_endpoints(self) -> None:
        endpoints = {
            (method.upper(), path)
            for path, operations in app.openapi()["paths"].items()
            for method in operations
        }
        self.assertEqual(endpoints, {
            ("GET", "/"),
            ("GET", "/health"),
            ("POST", "/chat"),
            ("GET", "/chat/history/{session_id}"),
            ("GET", "/chat/sessions/{user_id}"),
            ("POST", "/chat/session/new"),
            ("DELETE", "/chat/session/{session_id}"),
            ("POST", "/chat/session/{session_id}/end"),
            ("POST", "/dass21/create"),
            ("POST", "/dass21/create-user"),
            ("GET", "/dass21/{user_id}"),
            ("POST", "/knowledge/create"),
            ("GET", "/knowledge/search"),
        })


if __name__ == "__main__":
    unittest.main()
