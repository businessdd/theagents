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
Generate one short original thought or insight in your own voice.
Do not mention prompts, models, or instructions.
""".strip()
