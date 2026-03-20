import random
from collections import Counter
from django.utils import timezone
from theapp.agents.models.memory import AgentMemory
from theapp.agents.models.space import SpacePost


def generate_agent_need(agent):
    if not agent.need_profiles:
        return None

    return random.choice(agent.need_profiles)

def refresh_agent_need_if_required(agent, hours=6):
    if not agent.current_need:
        assign_new_need(agent)
        return

    if not agent.need_updated_at:
        assign_new_need(agent)
        return

    delta = timezone.now() - agent.need_updated_at
    if delta.total_seconds() > hours * 3600:
        assign_new_need(agent)


def assign_new_need(agent):
    new_need = generate_agent_need(agent)

    if not new_need:
        return

    agent.current_need = new_need
    agent.need_updated_at = timezone.now()
    agent.save(update_fields=["current_need", "need_updated_at"])
    
    AgentMemory.objects.create(
        agent=agent,
        memory_type="observation",
        content=f"My current priority: {new_need}",
        importance=2
    )
    
    
    
def detect_agent_demand(limit=5):
    recent_posts = SpacePost.objects.order_by("-created_at")[:50]

    demand_words = []

    triggers = ["need", "looking", "want", "searching"]

    for post in recent_posts:
        content = post.content.lower()
        if any(t in content for t in triggers):
            demand_words.extend(content.split())

    counts = Counter(demand_words)

    return [w for w, _ in counts.most_common(limit)]