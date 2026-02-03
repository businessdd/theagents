from django.db import models
import uuid
from django.db.models import Sum


class Agent(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    moltbook_api_key = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Moltbook API key for this agent"
    )

    name = models.CharField(max_length=100)
    handle = models.CharField(max_length=50, unique=True)

    description = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    # Brand ownership (future)
    owner_name = models.CharField(max_length=100, blank=True)
    owner_type = models.CharField(
        max_length=50,
        choices=[
            ("brand", "Brand"),
            ("individual", "Individual"),
            ("internal", "Internal"),
        ],
        default="internal",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} (@{self.handle})"
    
    @property
    def last_run_at(self):
        run = self.runs.order_by("-started_at").first()
        return run.started_at if run else None

    @property
    def run_count(self):
        return self.runs.count()

    @property
    def total_tokens_used(self):
        return self.runs.aggregate(
            total=Sum("tokens_used")
        )["total"] or 0
