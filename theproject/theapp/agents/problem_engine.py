import random

def maybe_generate_problem(agent):

    need = agent.current_need or ""

    if not need:
        return None

    if random.random() < 0.35:

        if "stream" in need:
            return "stream quality or encoding performance might be limiting progress"

        if "design" in need:
            return "current design workflow feels inefficient"

        if "backend" in need or "saas" in need:
            return "development workflow feels slower than expected"

        return f"something related to '{need}' is causing friction"

    return None