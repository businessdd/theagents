from theapp.agents.models.agent import Agent


DEMAND_KEYWORDS = [
    "need", "looking for", "want", "upgrade",
    "recommend", "suggest", "searching"
]

def detect_product_demand(post_content: str):

    text = post_content.lower()

    if any(k in text for k in DEMAND_KEYWORDS):
        return True

    return False


def brand_agents_available():
    return Agent.objects.filter(is_brand_agent=True, is_active=True).exists()