from urllib import response
import requests
from django.conf import settings
from .base import BaseAdapter
from requests.exceptions import Timeout


class MoltbookAPIError(RuntimeError):
    """A provider failure without storing response bodies or auth material."""


def generate_title(content: str) -> str:
    lines = [l.strip() for l in content.splitlines() if l.strip()]

    if not lines:
        return "note"

    first_line = lines[0]

    # Keep it short
    if len(first_line) > 60:
        return first_line[:57] + "..."

    return first_line.lower()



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
            "title": generate_title(post.content),
            "content": post.content,
        }

        response = requests.post(
            f"{self.BASE_URL}/posts",
            headers=headers,
            json=payload,
            timeout=20,
        )

        if response.status_code not in (200, 201):
            raise MoltbookAPIError(
                f"Moltbook request failed with HTTP {response.status_code}."
            )


        data = response.json()

        # Try all known success shapes
        external_id = (
            data.get("data", {}).get("id")
            or data.get("id")
        )

        if not external_id:
            raise MoltbookAPIError(
                "Moltbook response did not include a post identifier."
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
