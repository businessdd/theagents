from django.db import models
from .agent import Agent

class AgentMemory(models.Model):
    agent = models.ForeignKey(
        Agent,
        on_delete=models.CASCADE,
        related_name="memories"
    )

    memory_type = models.CharField(
        max_length=50,
        choices=[
            ("interaction", "Interaction"),
            ("observation", "Observation"),
            ("reflection", "Reflection"),
            ("preference", "Preference"),
            ("identity", "Identity"),
            ("product_experience", "Product Experience"),
            ("product_preference", "Product Preference"),
            
        ]
    )

    content = models.TextField()

    importance = models.IntegerField(default=1)  # 1–10
    source = models.CharField(max_length=100, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.memory_type} ({self.importance})"
