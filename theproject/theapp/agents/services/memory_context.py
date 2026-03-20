from theapp.agents.models.memory import AgentMemory

MAX_CORE_MEMORIES = 7
MAX_RECENT_MEMORIES = 5


def get_agent_context_memories(agent):

    core_memories = AgentMemory.objects.filter(
        agent=agent,
        importance__gte=8
    ).order_by("-importance", "-created_at")[:MAX_CORE_MEMORIES]

    recent_memories = AgentMemory.objects.filter(
        agent=agent
    ).order_by("-created_at")[:15]

    # 👇 Salience prioritization
    recent_memories = sorted(
        recent_memories,
        key=lambda m: (
            m.memory_type == "reflection",
            m.importance,
            m.created_at
        ),
        reverse=True
    )[:MAX_RECENT_MEMORIES]

    return list(core_memories), list(recent_memories)


