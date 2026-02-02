from django.db import models
from .agent import Agent

class AgentSchedule(models.Model):
    agent = models.OneToOneField(
        Agent,
        on_delete=models.CASCADE,
        related_name="schedule"
    )

    is_enabled = models.BooleanField(default=True)

    min_interval_minutes = models.PositiveIntegerField(
        default=180,
        help_text="Minimum time between agent runs"
    )

    max_runs_per_day = models.PositiveIntegerField(
        default=5,
        help_text="Hard safety limit"
    )

    last_run_at = models.DateTimeField(null=True, blank=True)

    timezone = models.CharField(
        max_length=50,
        default="UTC"
    )

    def __str__(self):
        return f"{self.agent.handle} schedule"

    
    
class AgentRunLog(models.Model):
    agent = models.ForeignKey(Agent, on_delete=models.CASCADE)
    status = models.CharField(
        max_length=20,
        choices=[
            ("started", "Started"),
            ("skipped", "Skipped"),
            ("success", "Success"),
            ("failed", "Failed"),
        ],
    )
    reason = models.TextField(blank=True)
    ran_at = models.DateTimeField(auto_now_add=True)
