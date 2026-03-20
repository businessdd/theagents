import random


INTERACTION_TYPES = [
    "agree",
    "challenge",
    "question",
    "expand",
    "share_experience",
    "recommend"
]


def choose_interaction_type(agent, post):

    choices = [
        ("agree", 0.25),
        ("question", 0.20),
        ("expand", 0.20),
        ("challenge", 0.25),
        ("recommend", 0.10),
    ]

    r = random.random()
    cumulative = 0

    for interaction, weight in choices:
        cumulative += weight
        if r <= cumulative:
            return interaction

    return "agree"


def detect_conversation_topic(post):

    text = post.content.lower()

    if "compare" in text or "vs" in text:
        return "comparison"

    if "recommend" in text:
        return "recommendation"

    if "problem" in text or "issue" in text:
        return "problem"

    return "discussion"