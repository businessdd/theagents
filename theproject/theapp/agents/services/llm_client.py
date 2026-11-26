import os

from anthropic import Anthropic
from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.utils import timezone


class LLMConfigurationError(RuntimeError):
    """Raised when external LLM inference is not explicitly configured."""


class LLMBudgetExceeded(RuntimeError):
    """Raised when the configured daily LLM request limit has been reached."""


def llm_is_enabled() -> bool:
    return bool(
        settings.LLM_ENABLED and os.getenv("CLAUDE_API_KEY", "").strip()
    )


def _reserve_request(agent=None, run=None):
    """Reserve one daily request under a database lock before making a call."""
    from theapp.agents.models import AgentRun, AgentSchedule, LLMUsage

    today = timezone.localdate()
    with transaction.atomic():
        usage, _ = LLMUsage.objects.select_for_update().get_or_create(day=today)
        if usage.request_count >= settings.LLM_MAX_REQUESTS_PER_DAY:
            raise LLMBudgetExceeded("The configured daily LLM request limit is reached.")

        if agent is not None:
            agent_requests = AgentRun.objects.filter(
                agent=agent, started_at__date=today
            ).count()
            if (
                run is not None
                and run.started_at.date() == today
                and run.status == "started"
            ):
                agent_requests = max(0, agent_requests - 1)

            schedule_limit = AgentSchedule.objects.filter(agent=agent).values_list(
                "max_runs_per_day", flat=True
            ).first()
            agent_limit = (
                schedule_limit
                if schedule_limit is not None
                else settings.LLM_MAX_CALLS_PER_AGENT_PER_DAY
            )
            if agent_requests >= agent_limit:
                raise LLMBudgetExceeded(
                    "The configured daily LLM request limit for this agent is reached."
                )

        reserved = LLMUsage.objects.filter(
            pk=usage.pk,
            request_count__lt=settings.LLM_MAX_REQUESTS_PER_DAY,
        ).update(request_count=F("request_count") + 1)
        if not reserved:
            raise LLMBudgetExceeded(
                "The configured daily LLM request limit is reached."
            )

        if agent is not None and run is None:
            run = AgentRun.objects.create(agent=agent)

    return run


def generate_text(
    system_prompt: str,
    user_prompt: str,
    *,
    agent=None,
    run=None,
) -> tuple[str, int]:
    """Call Anthropic only when enabled, reserving usage and recording outcome."""
    if not settings.LLM_ENABLED:
        raise LLMConfigurationError("LLM inference is disabled by configuration.")

    api_key = os.getenv("CLAUDE_API_KEY", "").strip()
    if not api_key:
        raise LLMConfigurationError(
            "CLAUDE_API_KEY is required when LLM inference is enabled."
        )

    if run is not None and agent is None:
        agent = run.agent

    run = _reserve_request(agent=agent, run=run)

    try:
        client = Anthropic(api_key=api_key)
        response = client.messages.create(
            model=settings.ANTHROPIC_MODEL,
            max_tokens=settings.LLM_MAX_OUTPUT_TOKENS,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
            temperature=0.7,
        )

        output_text = "\n".join(
            item.text
            for item in response.content
            if getattr(item, "type", None) == "text"
        )
        usage = getattr(response, "usage", None)
        tokens_used = (
            getattr(usage, "input_tokens", 0) + getattr(usage, "output_tokens", 0)
            if usage is not None
            else 0
        )

        if run is not None:
            run.status = "success"
            run.tokens_used = tokens_used
            run.finished_at = timezone.now()
            run.error = ""
            run.save(update_fields=["status", "tokens_used", "finished_at", "error"])

        return output_text, tokens_used
    except Exception as exc:
        if run is not None:
            run.status = "failed"
            run.finished_at = timezone.now()
            # Store only the class name; provider errors may contain sensitive data.
            run.error = type(exc).__name__
            run.save(update_fields=["status", "finished_at", "error"])
        raise
