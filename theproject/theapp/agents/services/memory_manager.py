from theapp.agents.models import AgentMemory

def prune_agent_memories(agent):
    qs = AgentMemory.objects.filter(agent=agent).order_by("-created_at")

    if qs.count() <= 200:
        return

    # Preserve identity always
    identity_ids = qs.filter(memory_type="identity").values_list("id", flat=True)

    # Delete oldest non-identity
    deletable = qs.exclude(id__in=identity_ids)[200:]

    AgentMemory.objects.filter(id__in=deletable).delete()
    
def should_store_reflection(agent, new_reflection):
    recent = agent.memories.filter(
        memory_type="reflection"
    ).order_by("-created_at")[:5]

    for mem in recent:
        if mem.content == new_reflection:
            return False

    return True

