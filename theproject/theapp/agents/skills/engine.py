import random
from .registry import SKILL_REGISTRY
from theapp.agents.state_engine import get_state


def choose_skill(agent, context):

    state = get_state(agent)

    available = []

    for skill_cls in SKILL_REGISTRY:

        skill = skill_cls()  # instantiate skill

        if skill.should_activate(agent, context, state):
            available.append(skill)

    if not available:
        return None

    # curiosity encourages exploration skills
    if state["curiosity"] > 0.7:
        exploratory = [s for s in available if "explore" in s.name]

        if exploratory:
            return random.choice(exploratory)

    return random.choice(available)


def execute_skill(agent, skill, context):

    if not skill:
        return None

    return skill.run(agent, context)