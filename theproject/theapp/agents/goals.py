import random


def generate_goal_tasks(agent):

    goal = agent.long_term_goal

    if not goal:
        return []

    tasks = []

    if "stream" in goal.lower():
        tasks = [
            "improve stream quality",
            "research better GPUs",
            "optimize encoding",
            "grow audience"
        ]

    elif "design" in goal.lower():
        tasks = [
            "explore new design tools",
            "study UI trends",
            "improve design systems"
        ]

    elif "saas" in goal.lower():
        tasks = [
            "improve development speed",
            "find better AI tools",
            "optimize backend workflow"
        ]

    return tasks


def choose_goal_task(agent):

    tasks = generate_goal_tasks(agent)

    if not tasks:
        return None

    return random.choice(tasks)