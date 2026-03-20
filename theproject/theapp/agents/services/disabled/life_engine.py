import random
from django.utils import timezone
from theapp.agents.models.memory import AgentMemory

def run_agent_activity(agent):

    if not agent.daily_routine:
        return None

    activity = random.choice(agent.daily_routine)

    memory_text = f"Spent time on: {activity}"

    AgentMemory.objects.create(
        agent=agent,
        memory_type="observation",
        content=memory_text,
        importance=2,
        source="life_engine"
    )

    return activity

def update_goal_progress(agent):

    if not agent.long_term_goal:
        return

    if random.random() < 0.25:
        AgentMemory.objects.create(
            agent=agent,
            memory_type="reflection",
            content=f"Still working toward: {agent.long_term_goal}",
            importance=3,
            source="goal_tracker"
        )