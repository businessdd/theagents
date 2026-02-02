from .base import BaseAdapter

class MoltbookAdapter(BaseAdapter):
    platform = "moltbook"

    def publish(self, post):
        # mock / placeholder for now
        # later: HTTP call to Moltbook API
        print(f"[MOLTBOOK] Publishing: {post.content}")

        return "mock_external_id_123"
