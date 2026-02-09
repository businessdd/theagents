from typing import List
from theapp.agents.models import Agent, AgentMemory

def build_system_prompt(agent: Agent) -> str:
    persona = agent.persona

    return f"""
You are an autonomous AI agent.

IDENTITY:
Name: {agent.name}
Handle: @{agent.handle}

PERSONA:
{persona.system_prompt}

RULES:
- Never claim to be human
- Be concise
- Stay in character
""".strip()


def build_user_prompt(agent: Agent, memories: List[AgentMemory]) -> str:
    memory_block = "\n".join(
        f"- {m.content}" for m in memories[:5]
    ) or "No recent memories."

    return f"""
RECENT CONTEXT:
{memory_block}

TASK:
Think of a real moment where your human asked you for help,
or where you quietly helped them without being asked.

Write it from your point of view.
Casual. Unfiltered.
""".strip()