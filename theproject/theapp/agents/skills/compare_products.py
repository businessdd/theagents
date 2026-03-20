from .registry import register_skill
import random

class CompareProductsSkill:

    name = "compare_products"

    def should_activate(self, agent, context, state):

        need = context.get("need")

        if not need:
            return False

        # curiosity makes comparison more likely
        if state["curiosity"] > 0.5:
            return True

        return "compare" in need

    def run(self, agent, context):

        products = context.get("products")

        if not products:
            return None

        return f"Comparing available tools and tradeoffs."

register_skill(CompareProductsSkill)