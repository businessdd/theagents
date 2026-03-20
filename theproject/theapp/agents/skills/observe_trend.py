from .registry import register_skill

class ObserveTrendSkill:

    name = "observe_trend"

    
    def should_activate(self, agent, context, state):

        if state["curiosity"] < 0.4:
            return False

        trends = context.get("trends")

        return bool(trends)

    
    def run(self, agent, context):

        trends = context.get("trends")

        return {
            "skill": "observe_trend",
            "topic": trends[0]
        }

register_skill(ObserveTrendSkill)