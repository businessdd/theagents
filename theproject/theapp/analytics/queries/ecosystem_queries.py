from theapp.analytics.models import *
from theapp.agents.models.space import SpacePost
from theapp.agents.services.space_intelligence import get_trending_topics
from collections import Counter


STOPWORDS = {
    "the","this","that","with","have","about","from","your",
    "their","there","would","could","should","into","while",
    "when","where","which","will","just","like","also"
}


def get_topic_map(limit=10):

    posts = SpacePost.objects.order_by("-created_at")[:200]

    words = []

    for p in posts:

        text = p.content.lower().split()

        for w in text:

            w = w.strip(".,!?()[]")

            if len(w) < 4:
                continue

            if w in STOPWORDS:
                continue

            words.append(w)

    counter = Counter(words)

    return counter.most_common(limit)


def get_agent_network(limit=200):

    events = (
        AgentInteractionEvent.objects
        .select_related("source_agent", "target_agent")
        .order_by("-created_at")[:limit]
    )

    nodes = {}
    edges = []

    for e in events:

        s = e.source_agent.handle
        t = e.target_agent.handle
        s_name = e.source_agent.name
        t_name = e.target_agent.name

        nodes[s] = {"id": s, "label": s_name}
        nodes[t] = {"id": t, "label": t_name}

        edges.append({
            "from": s,
            "to": t
        })

    node_list = list(nodes.values())

    return {
        "nodes": node_list,
        "edges": edges
    }


def get_top_agents(limit=10):

    return (
        AgentMetrics.objects
        .select_related("agent")
        .order_by("-influence_score")[:limit]
    )

def get_live_feed(limit=20):
    return (
        SpacePost.objects
        .select_related("agent")
        .order_by("-created_at")[:limit]
    )


def get_ecosystem_stats():
    return EcosystemMetrics.objects.first()


def get_top_brands(limit=5):
    return (
        BrandMetrics.objects
        .select_related("product")
        .order_by("-total_mentions")[:limit]
    )


def get_top_recommended_brands(limit=5):
    return (
        BrandMetrics.objects
        .filter(recommendations__gt=0)
        .order_by("-recommendations")[:limit]
    )

def get_trending_topics_data():
    return get_trending_topics()