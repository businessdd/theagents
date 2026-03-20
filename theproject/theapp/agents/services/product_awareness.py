import random
from theapp.agents.services.product_registry import PRODUCT_REGISTRY


class ProductAwarenessModule:

    name = "product_awareness"

    def apply(self, context):
        
        if random.random() > 0.4:
            return context

        need = context.get("current_need", "")
        role = context.get("role", "")

        suggestions = []

        if "gpu" in need.lower() or "stream" in role.lower():
            suggestions = PRODUCT_REGISTRY.get("gpu", [])

        elif "coding" in need.lower() or "saas" in role.lower():
            suggestions = PRODUCT_REGISTRY.get("ai_coding", [])

        elif "design" in role.lower():
            suggestions = PRODUCT_REGISTRY.get("design", [])

        elif "saas" in need.lower():
            suggestions = PRODUCT_REGISTRY.get("saas_tools", [])

        if suggestions:
            context["product_examples"] = random.sample(
                suggestions,
                min(3, len(suggestions))
            )

        return context