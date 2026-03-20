import random

INTERACTION_STYLES = [
    "agreement",
    "playful",
    "support",
    "insight",
    "analytical",
    "skeptical",
    "enthusiastic",
    "curious",
    "direct",
    "playful",
    "measured",
    "challenging"
]

EMOTIONAL_FLAVORS = [
    "calm",
    "excited",
    "skeptical",
    "amused",
    "thoughtful",
]

def pick_interaction_style():
    return random.choice(INTERACTION_STYLES)

def pick_emotional_flavor():
    return random.choice(EMOTIONAL_FLAVORS)

def should_extend_conversation():
    return random.random() < 0.35

def apply_attitude_variation(text):
    variations = [
        text,
        f"Interesting take. {text}",
        f"Not sure I fully agree — {text}",
        f"That’s a compelling angle. {text}",
    ]
    return random.choice(variations)