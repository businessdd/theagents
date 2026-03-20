from celery import shared_task
from theapp.agents.models import Agent
from theapp.agents.services.disabled.agent_executor import run_agent_once


@shared_task
def agent_thought_loop(agent_id):
    return  # Deprecated — TheSpace-first architecture

# @shared_task
# def agent_thought_loop(agent_id: int):
#     try:
#         agent = Agent.objects.get(id=agent_id)
#     except Agent.DoesNotExist:
#         return

#     run_agent_once(agent)

# @shared_task
# def agent_thought_loop():
#     agents = Agent.objects.filter(is_active=True)

#     for agent in agents:
#         run_agent_once(agent)
