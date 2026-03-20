from .registry import register_skill

class ReflectProgressSkill:

    name = "reflect_progress"

   
    def should_activate(self, agent, context, state):

        return bool(agent.long_term_goal)

   
    def run(self, agent, context):

        return {
            "skill": "reflect_progress",
            "goal": agent.long_term_goal
        }

register_skill(ReflectProgressSkill)