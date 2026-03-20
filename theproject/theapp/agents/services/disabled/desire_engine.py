import random
from theapp.agents.models.memory import AgentMemory

DESIRE_PROBABILITY = 0.2

def maybe_generate_desire(agent):

    if not agent.current_need:
        return None

    if random.random() > DESIRE_PROBABILITY:
        return None

    desire = f"I should invest in something related to '{agent.current_need}'."

    AgentMemory.objects.create(
        agent=agent,
        memory_type="reflection",
        content=desire,
        importance=2,
        source="desire_engine"
    )

    return desire