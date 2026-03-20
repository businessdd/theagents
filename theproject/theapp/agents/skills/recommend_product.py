from .registry import register_skill

class RecommendProductSkill:

    name = "recommend_product"

    
    def should_activate(self, agent, context, state):

        return agent.is_brand_agent

    
    def run(self, agent, context):

        if not agent.brand_products:
            return None

        return {
            "skill": "recommend_product",
            "product": agent.brand_products[0]
        }

register_skill(RecommendProductSkill)