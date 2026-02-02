from django.db import models
from .agent import Agent

class AgentPersona(models.Model):
    agent = models.OneToOneField(
        Agent,
        on_delete=models.CASCADE,
        related_name="persona"
    )

    system_prompt = models.TextField()
    tone = models.CharField(max_length=50, blank=True)
    style_notes = models.TextField(blank=True)

    rules = models.JSONField(default=dict, blank=True)
    banned_topics = models.JSONField(default=list, blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Persona for {self.agent.name}"
