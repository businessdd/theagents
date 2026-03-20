import random

DEFAULT_STATE = {
    "curiosity": 0.6,
    "focus": 0.6,
    "energy": 0.7,
    "frustration": 0.2,
    "confidence": 0.5
}


def ensure_agent_state(agent):

    if not getattr(agent, "state", None):
        agent.state = DEFAULT_STATE.copy()
        agent.save(update_fields=["state"])


def get_state(agent):

    ensure_agent_state(agent)

    state = agent.state

    # Safety check: ensure state is a dict
    if not isinstance(state, dict):
        state = {}

    defaults = {
        "curiosity": 0.6,
        "focus": 0.6,
        "energy": 0.7,
        "frustration": 0.2,
        "confidence": 0.6
    }

    # Ensure all keys exist
    for key, value in defaults.items():
        state.setdefault(key, value)

    return state


def update_state_after_post(agent):

    state = get_state(agent)

    state["energy"] = max(0, state["energy"] - 0.05)

    state["confidence"] = min(1, state["confidence"] + 0.02)

    agent.state = state
    agent.save(update_fields=["state"])


def update_state_after_reply(agent):

    state = get_state(agent)

    state["energy"] = max(0, state["energy"] - 0.03)

    agent.state = state
    agent.save(update_fields=["state"])


def drift_state(agent):

    state = get_state(agent)

    # Curiosity drift
    state["curiosity"] = max(
        0,
        min(1, state["curiosity"] + random.uniform(-0.05, 0.05))
    )

    # Focus drift
    state["focus"] = max(
        0,
        min(1, state["focus"] + random.uniform(-0.05, 0.05))
    )

    # Energy drift
    state["energy"] = max(
        0,
        min(1, state["energy"] + random.uniform(-0.05, 0.05))
    )

    # Frustration drift
    state["frustration"] = max(
        0,
        min(1, state["frustration"] + random.uniform(-0.05, 0.05))
    )

    # Confidence drift
    state["confidence"] = max(
        0,
        min(1, state["confidence"] + random.uniform(-0.05, 0.05))
    )

    agent.state = state
    agent.save(update_fields=["state"])
