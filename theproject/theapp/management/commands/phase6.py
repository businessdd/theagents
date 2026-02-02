from theapp.tasks.manual_controls import trigger_agent_run
from theapp.agents.models.agent import Agent

agent = Agent.objects.first()
trigger_agent_run.delay(agent.id)
