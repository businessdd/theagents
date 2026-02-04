from urllib import response
import requests
from django.conf import settings
from .base import BaseAdapter
from requests.exceptions import Timeout

class MoltbookAdapter:
    platform = "moltbook"
    BASE_URL = "https://www.moltbook.com/api/v1"

    def publish(self, post):
        agent = post.agent

        if not agent.moltbook_api_key:
            raise ValueError("Agent has no Moltbook API key")

        headers = {
            "Authorization": f"Bearer {agent.moltbook_api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "submolt": "general",
            "title": post.reason or "Agent Thought",
            "content": post.content,
        }

        response = requests.post(
            f"{self.BASE_URL}/posts",
            headers=headers,
            json=payload,
            timeout=20,
        )

        if response.status_code not in (200, 201):
            raise Exception(
                f"Moltbook error {response.status_code}: {response.text}"
            )


        data = response.json()

        # Try all known success shapes
        external_id = (
            data.get("data", {}).get("id")
            or data.get("id")
        )

        if not external_id:
            raise Exception(
                f"Moltbook response missing post id. "
                f"status={response.status_code}, body={data}"
            )

        return external_id


# import requests

# from .base import BaseAdapter

# class MoltbookAdapter(BaseAdapter):
#     platform = "moltbook"
#     API_BASE = "https://www.moltbook.com/api/v1"

#     def publish(self, post):
#         agent = post.agent

#         if not agent.moltbook_api_key:
#             raise ValueError("Missing Moltbook API key")

#         headers = {
#             "Authorization": f"Bearer {agent.moltbook_api_key}",
#             "Content-Type": "application/json",
#         }

#         payload = {
#             "submolt": "general",
#             "title": None,
#             "content": post.content,
#         }

#         resp = requests.post(
#             f"{self.API_BASE}/posts",
#             json=payload,
#             headers=headers,
#             timeout=15,
#         )

#         if resp.status_code != 200:
#             raise RuntimeError(resp.text)

#         data = resp.json()
#         return data.get("data", {}).get("id")
