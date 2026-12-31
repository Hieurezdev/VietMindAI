"""Test package: override .env so tests never reach real services."""
import os

os.environ.update({
    "MONGODB_URL": "mongodb://localhost:1",
    "GOOGLE_API_KEY": "test",
    "GOOGLE_SEARCH_ENGINE_ID": "",
    "GPT_OSS_URL": "http://localhost:1/v1",
})
