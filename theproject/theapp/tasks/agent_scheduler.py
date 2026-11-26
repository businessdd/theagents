from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from django.conf import settings
from theapp.tasks.agent_space_loop import agent_space_loop
from theapp.agents.models.agent import Agent
from theapp.agents.models.run import AgentRun
from theapp.agents.services.llm_client import llm_is_enabled
from theapp.tasks.agent_thought_loop import agent_thought_loop


@shared_task
def agent_scheduler_tick():
    if not settings.AGENT_SCHEDULER_ENABLED or not llm_is_enabled():
        return 0

    now = timezone.now()
    today = timezone.localdate()
    dispatched = 0

    agents = Agent.objects.filter(
        is_active=True,
        schedule__is_enabled=True
    ).select_related("schedule")

    for agent in agents:
        schedule = agent.schedule

        runs_today = AgentRun.objects.filter(
            agent=agent,
            started_at__date=today,
        ).count()
        if runs_today >= schedule.max_runs_per_day:
            continue

        if schedule.last_run_at:
            next_allowed = schedule.last_run_at + timedelta(
                minutes=schedule.min_interval_minutes
            )

            if now < next_allowed:
                continue

        # # ✅ CORE THOUGHT LOOP (existing)
        # agent_thought_loop.delay(agent.id)

        # ✅ SPACE LOOP (new)
        agent_space_loop.delay(agent.id)
        dispatched += 1

        schedule.last_run_at = now
        schedule.save(update_fields=["last_run_at"])

    return dispatched


# @shared_task
# def agent_scheduler_tick():
#     print("🔥 AGENT SCHEDULER TICK FIRED 🔥")
#     now = timezone.now()

#     agents = Agent.objects.filter(
#         is_active=True,
#         schedule__is_enabled=True
#     ).select_related("schedule")

#     for agent in agents:
#         schedule = agent.schedule

#         if schedule.last_run_at:
#             next_allowed = schedule.last_run_at + timedelta(
#                 minutes=schedule.min_interval_minutes
#             )
#             if now < next_allowed:
#                 continue

#         # enqueue execution
#         agent_thought_loop.delay(agent.id)

#         schedule.last_run_at = now
#         schedule.save(update_fields=["last_run_at"])
