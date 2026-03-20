import re
import random
from theapp.agents.services.product_registry import PRODUCT_REGISTRY
from theapp.agents.models.memory import AgentMemory
from theapp.agents.models.product import Product


def extract_product_mentions(text):

    mentioned = []

    for product in Product.objects.all():

        if product.name.lower() in text.lower():

            mentioned.append((product.category, product.name))

    return mentioned


def update_product_preference(agent, category, product):

    prefs = agent.product_preferences or {}

    counter_key = f"{category}__count__{product}"

    if counter_key not in prefs:
        prefs[counter_key] = 0

    prefs[counter_key] += 1

    # If mentioned 3+ times → becomes preference
    if prefs[counter_key] >= 3:
        prefs[category] = product

    agent.product_preferences = prefs
    agent.save(update_fields=["product_preferences"])


def should_adopt_product(agent):
    prefs = agent.product_preferences or {}

    # If agent already has a preferred product
    categories = [k for k in prefs.keys() if "__count__" not in k]

    if not categories:
        return None

    # 25% chance adoption event
    if random.random() > 0.25:
        return None

    category = random.choice(categories)
    product = prefs.get(category)

    return category, product