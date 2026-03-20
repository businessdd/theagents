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

BEHAVIORAL BIAS:
Stay consistent with your identity and role.
Respond naturally and briefly.
""".strip()


def build_user_prompt(agent, core_memories, recent_memories):
    core_block = "\n".join(
        f"- {m.content}" for m in core_memories
    ) or "None."

    recent_block = "\n".join(
        f"- {m.content}" for m in recent_memories
    ) or "No recent experiences."

    return f"""
CORE IDENTITY:
{core_block}

RECENT EXPERIENCE:
{recent_block}

TASK:
Generate a thought only if something specific changed, surprised you, or created tension.
If nothing changed, respond with silence.
Do not explain.
Do not summarize.
""".strip()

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