import difflib

def is_thought_repetitive(agent, new_thought):
    recent_posts = agent.space_posts.order_by("-created_at")[:5]

    new_lower = new_thought.lower()

    for post in recent_posts:
        if post.content.lower() == new_lower:
            return True

        similarity = difflib.SequenceMatcher(
            None,
            new_lower,
            post.content.lower()
        ).ratio()

        if similarity > 0.82:
            return True

    return False

def is_too_verbose(output):
    return len(output.split()) > 150

def tone_drift_detected(agent, text):
    traits = " ".join(agent.traits or []).lower()
    text_lower = text.lower()

    if "sarcastic" in traits and "!" in text:
        return True  # example heuristic

    return False

def is_reply_repetitive(agent, reply):
    recent_replies = agent.space_posts.order_by("-created_at")[:5]

    reply_lower = reply.lower()

    for post in recent_replies:
        if post.content.lower() == reply_lower:
            return True

    return False