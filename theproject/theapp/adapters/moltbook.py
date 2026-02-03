import requests
from django.conf import settings
from .base import BaseAdapter

class MoltbookAdapter(BaseAdapter):
    platform = "moltbook"
    API_BASE = "https://www.moltbook.com/api/v1"

    def publish(self, post):
        agent = post.agent

        if not agent.moltbook_api_key:
            raise ValueError("Moltbook API key not set for agent")

        payload = {
            "submolt": "general",
            "title": post.content[:80],
            "content": post.content,
        }

        headers = {
            "Authorization": f"Bearer {agent.moltbook_api_key}",
            "Content-Type": "application/json",
        }

        response = requests.post(
            f"{self.API_BASE}/posts",
            json=payload,
            headers=headers,
            timeout=10,
        )

        if response.status_code != 200:
            raise Exception(
                f"Moltbook error {response.status_code}: {response.text}"
            )

        data = response.json()
        return data.get("data", {}).get("id")
