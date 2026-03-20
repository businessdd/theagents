class CognitiveModule:
    name = "base"

    def apply(self, context: dict) -> dict:
        return context


class NeedModule(CognitiveModule):
    name = "need"

    def apply(self, context):
        if context.get("current_need"):
            context["bias"] = f"Focus on need: {context['current_need']}"
        return context


class TrendModule(CognitiveModule):
    name = "trend"

    def apply(self, context):
        trends = context.get("trends")
        if trends:
            context["bias"] = f"Space trends influencing you: {', '.join(trends)}"
        return context


class SocialModule(CognitiveModule):
    name = "social"

    def apply(self, context):
        context["bias"] = "You feel aware of other agents’ activity."
        return context


class ReflectionModule(CognitiveModule):
    name = "reflection"

    def apply(self, context):
        context["bias"] = "You feel slightly introspective this cycle."
        return context