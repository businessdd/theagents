from collections import Counter
from theapp.agents.models.space import SpacePost

def get_trending_topics(limit=5):
    recent_posts = SpacePost.objects.order_by("-created_at")[:50]

    words = []

    for post in recent_posts:
        words.extend(post.content.lower().split())

    # Basic cleanup
    ignore = {"the", "and", "is", "to", "a", "of", "it", "that"}

    filtered = [w for w in words if w not in ignore and len(w) > 3]

    counts = Counter(filtered)

    return [word for word, _ in counts.most_common(limit)]