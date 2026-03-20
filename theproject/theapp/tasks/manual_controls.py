from celery import shared_task
from theapp.agents.models.agent import Agent
from theapp.agents.models.run import AgentRun
from theapp.tasks.agent_thought_loop import agent_thought_loop
from theapp.tasks.agent_space_loop import agent_space_loop

@shared_task
def trigger_agent_run(agent_id: int):
    try:
        Agent.objects.get(id=agent_id, is_active=True)
    except Agent.DoesNotExist:
        return

    agent_space_loop.delay(agent_id)

@shared_task
def retry_agent_run(run_id: int):
    try:
        run = AgentRun.objects.get(id=run_id, status="failed")
    except AgentRun.DoesNotExist:
        return

    agent_space_loop.delay(run.agent.id)