class BaseAdapter:
    platform = None  # e.g. "moltbook"

    def publish(self, post):
        """
        Takes an AgentPost
        Publishes it externally
        Returns external_id
        """
        raise NotImplementedError
