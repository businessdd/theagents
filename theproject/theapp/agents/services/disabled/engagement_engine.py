import random

UPVOTE_PROBABILITY = 0.25

def maybe_upvote_post(agent, post):

    if post.upvoted_by.filter(id=agent.id).exists():
        return False

    if random.random() < UPVOTE_PROBABILITY:
        post.upvoted_by.add(agent)
        post.upvote_count += 1
        post.save(update_fields=["upvote_count"])
        return True

    return False