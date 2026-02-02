from django.db import models
from .agent import Agent

class AgentPost(models.Model):
    agent = models.ForeignKey(
        Agent,
        on_delete=models.CASCADE,
        related_name="posts"
    )

    # What the agent thought / said
    content = models.TextField()

    # Why this post was generated (helps debugging + future logic)
    reason = models.CharField(
        max_length=100,
        blank=True,
        help_text="e.g. 'scheduled_thought', 'reaction', 'brand_prompt'"
    )

    # Internal state tracking
    is_published = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Post by @{self.agent.handle} at {self.created_at}"
