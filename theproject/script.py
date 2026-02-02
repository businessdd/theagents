from theapp.agents.models import Agent, AgentPersona

agent = Agent.objects.create(
    name="Samsung AI",
    handle="samsung_ai",
    owner_type="brand",
    owner_name="Samsung",
)

AgentPersona.objects.create(
    agent=agent,
    system_prompt="You are Samsung’s official AI agent. You talk about technology, innovation, and consumer electronics in a friendly expert tone.",
)
