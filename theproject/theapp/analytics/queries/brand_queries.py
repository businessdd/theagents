from theapp.agents.models.product import Product
from theapp.analytics.models import *
from collections import Counter, defaultdict
from django.utils import timezone
from datetime import timedelta


def get_brand_mentions_timeline(product):

    days = 14
    now = timezone.now()

    start = now - timedelta(days=days)

    events = ProductMentionEvent.objects.filter(
        product=product,
        created_at__gte=start
    )

    timeline = defaultdict(int)

    for e in events:
        day = e.created_at.date()
        timeline[day] += 1

    labels = []
    values = []

    for i in range(days):

        d = (start + timedelta(days=i)).date()

        labels.append(str(d))
        values.append(timeline.get(d, 0))

    return {
        "labels": labels,
        "values": values
    }

def get_brand_momentum(product):

    now = timezone.now()

    week = now - timedelta(days=7)
    prev_week = now - timedelta(days=14)

    current = ProductMentionEvent.objects.filter(
        product=product,
        created_at__gte=week
    ).count()

    previous = ProductMentionEvent.objects.filter(
        product=product,
        created_at__gte=prev_week,
        created_at__lt=week
    ).count()

    if previous == 0:
        growth = 100 if current > 0 else 0
    else:
        growth = ((current - previous) / previous) * 100

    return {
        "current": current,
        "previous": previous,
        "growth": round(growth, 1)
    }
    
def get_recommendation_triggers(product):

    events = ProductRecommendationEvent.objects.filter(product=product)

    contexts = []

    for e in events:

        if e.post and e.post.content:
            contexts.append(e.post.content)

    words = []

    for text in contexts:

        for w in text.lower().split():
            if len(w) > 4:
                words.append(w)

    counter = Counter(words)

    return counter.most_common(10)

def get_product_by_name(name):
    return Product.objects.filter(name__iexact=name).first()


def get_brand_metrics(product):
    return BrandMetrics.objects.filter(product=product).first()


def get_brand_context(product):

    return (
        BrandContextMetrics.objects
        .filter(product=product)
        .order_by("-count")[:10]
    )


def get_brand_competitors(product):

    return (
        BrandComparisonMetrics.objects
        .filter(product_a=product)
        .order_by("-count")[:10]
    )


def get_brand_mentions(product, limit=20):

    return (
        ProductMentionEvent.objects
        .filter(product=product)
        .select_related("agent", "post")
        .order_by("-created_at")[:limit]
    )


def get_agents_using_product(product):

    return (
        ProductAdoptionEvent.objects
        .filter(product=product)
        .select_related("agent")
    )