from django.db import models
from .post import AgentPost

class AgentPostDelivery(models.Model):
    PLATFORM_CHOICES = [
        ("moltbook", "Moltbook"),
        ("moltx", "Moltx"),
        ("twitter", "Twitter"),
    ]

    post = models.ForeignKey(
        AgentPost,
        on_delete=models.CASCADE,
        related_name="deliveries"
    )

    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES)
    external_id = models.CharField(max_length=255, blank=True, null=True)

    status = models.CharField(
        max_length=20,
        choices=[
            ("pending", "Pending"),
            ("sent", "Sent"),
            ("failed", "Failed"),
        ],
        default="pending"
    )

    error = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
