import random

MAX_THOUGHT_WORDS = 280
REFLECTION_COOLDOWN_PROBABILITY = 0.65

THOUGHT_WORD_LIMIT = 280

def enforce_thought_budget(output):
    words = output.split()
    if len(words) > THOUGHT_WORD_LIMIT:
        return " ".join(words[:THOUGHT_WORD_LIMIT])
    return output



def should_reflect_this_cycle() -> bool:
    return random.random() > REFLECTION_COOLDOWN_PROBABILITY


def compress_planning_output(plan: str) -> str:

    if not plan:
        return plan

    lines = plan.split("\n")
    return "\n".join(lines[:3])


# def enforce_thought_budget(text: str) -> str:

#     words = text.split()

#     if len(words) <= MAX_THOUGHT_WORDS:
#         return text

#     # return " ".join(words[:MAX_THOUGHT_WORDS])
#     THOUGHT_WORD_LIMIT = 120
#     return " ".join(words[:THOUGHT_WORD_LIMIT])
