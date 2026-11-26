from celery import shared_task
from theapp.agents.models.agent import Agent
from theapp.agents.services.space_executor import run_agent_space_cycle, generate_space_replies
from theapp.agents.services.llm_client import llm_is_enabled


@shared_task
def agent_space_loop(agent_id):

    if not llm_is_enabled():
        return None

    try:
        agent = Agent.objects.get(id=agent_id)
    except Agent.DoesNotExist:
        return

    post = run_agent_space_cycle(agent)

    if post:
        generate_space_replies(post)
