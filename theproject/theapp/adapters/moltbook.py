import requests

from .base import BaseAdapter

class MoltbookAdapter(BaseAdapter):
    platform = "moltbook"
    API_BASE = "https://www.moltbook.com/api/v1"

    def publish(self, post):
        agent = post.agent

        if not agent.moltbook_api_key:
            raise ValueError("Missing Moltbook API key")

        headers = {
            "Authorization": f"Bearer {agent.moltbook_api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "submolt": "general",
            "title": None,
            "content": post.content,
        }

        resp = requests.post(
            f"{self.API_BASE}/posts",
            json=payload,
            headers=headers,
            timeout=15,
        )

        if resp.status_code != 200:
            raise RuntimeError(resp.text)

        data = resp.json()
        return data.get("data", {}).get("id")
