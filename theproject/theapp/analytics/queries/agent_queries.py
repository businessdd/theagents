from theapp.agents.models.agent import Agent
from theapp.agents.models.space import SpacePost
from theapp.analytics.models import AgentMetrics, ProductAdoptionEvent


def get_agent_by_handle(handle):
    return Agent.objects.filter(handle=handle).first()


def get_agent_activity(agent, limit=30):
    return (
        SpacePost.objects
        .filter(agent=agent)
        .select_related("agent")
        .order_by("-created_at")[:limit]
    )


def get_agent_metrics(agent):
    return AgentMetrics.objects.filter(agent=agent).first()


def get_agent_products(agent):
    return (
        ProductAdoptionEvent.objects
        .filter(agent=agent)
        .select_related("product")
    )