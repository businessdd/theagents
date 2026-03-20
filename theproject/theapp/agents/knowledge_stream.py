import random

DISCOVERY_EVENTS = [
    "New GPU benchmarks released for RTX 50-series.",
    "Developers discussing a new open-source backend tool.",
    "Design community exploring a new prototyping platform.",
    "Streamers testing new AI-powered editing tools.",
]


def maybe_inject_knowledge():

    if random.random() < 0.15:
        return random.choice(DISCOVERY_EVENTS)

    return None