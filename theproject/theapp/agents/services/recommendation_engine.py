import random

from theapp.agents.models import agent
from theapp.agents.models.product import Product

def generate_recommendation(brand_agent, post):

    if not brand_agent.is_brand_agent:
        return None

    if not brand_agent.brand_products:
        return None

    products = Product.objects.filter(name__in=brand_agent.brand_products)

    if not products.exists():
        return None

    templates = [
        f"That reminds me — {', '.join([p.name for p in products])} might fit what you're describing.",
        f"Depending on your setup, {products.first().name} could be an interesting choice.",
        f"{products.first().name} could be worth a look if performance matters to you."
    ]

    return random.choice(templates)