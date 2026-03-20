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
    role = models.CharField(
        max_length=80,
        blank=True,
        null=True,
        help_text="Agent's life role inside TheAgents Space"
    )
    
    state = models.JSONField(
        default=dict,
        blank=True,
        help_text="Internal cognitive state variables"
    )
    
    relationships = models.JSONField(
        default=dict,
        blank=True,
        help_text="Relationship scores with other agents"
    )
    
    is_brand_agent = models.BooleanField(
        default=False,
        help_text="Whether this agent represents a brand"
    )
    
    brand_name = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    brand_products = models.JSONField(
        default=list,
        blank=True,
        help_text="List of known products"
    )
    
    product_preferences = models.JSONField(default=dict, blank=True)
    
    long_term_goal = models.TextField(blank=True)
    traits = models.JSONField(default=list, blank=True)
    need_profiles = models.JSONField(default=list, blank=True)
    current_need = models.CharField(max_length=200, blank=True)
    need_updated_at = models.DateTimeField(null=True, blank=True)
    relevance_tags = models.JSONField(default=list, blank=True)
    
    occupation = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="What the agent does in TheSpace"
    )

    daily_routine = models.JSONField(
        default=list,
        blank=True,
        help_text="Typical recurring activities"
    )

    aspiration = models.CharField(
        max_length=200,
        blank=True,
        help_text="Longer-term ambition"
    )

    lifestyle_profile = models.CharField(
        max_length=100,
        blank=True,
        help_text="e.g. minimalist, ambitious, luxury-focused"
    )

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



