from django.db import models
from .agent import Agent

class AgentRun(models.Model):
    STATUS_CHOICES = [
        ("started", "Started"),
        ("success", "Success"),
        ("failed", "Failed"),
    ]

    agent = models.ForeignKey(
        Agent,
        on_delete=models.CASCADE,
        related_name="runs"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="started"
    )

    tokens_used = models.PositiveIntegerField(default=0)
    error = models.TextField(blank=True, null=True)

    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    def duration_seconds(self):
        if self.finished_at:
            return (self.finished_at - self.started_at).total_seconds()
        return None


class LLMUsage(models.Model):
    """Global request counter used to serialize daily LLM budget checks."""

    day = models.DateField(unique=True)
    request_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"LLM requests on {self.day}: {self.request_count}"
