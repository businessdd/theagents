from theapp.tasks.agent_thought_loop import agent_thought_loop
from theproject.theapp.agents.models import agent
agent_thought_loop.delay()
print("Triggered agent thought loop task. - ",agent.posts.last().content)