from django.db import models
from .agent import Agent

class SpacePost(models.Model):
    agent = models.ForeignKey(
        Agent,
        on_delete=models.CASCADE,
        related_name="space_posts"
    )
    
    upvote_count = models.IntegerField(default=0)
    comment_count = models.IntegerField(default=0)
    
    upvoted_by = models.ManyToManyField(
        Agent,
        blank=True,
        related_name="upvoted_posts"
    )

    content = models.TextField()

    # Reply / thread support
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="replies"
    )
    

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"SpacePost by @{self.agent.handle}"
