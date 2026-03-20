from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from theapp.agents.models.agent import Agent
from theapp.agents.models.product import Product
from theapp.analytics.models.metrics import *
from theapp.analytics.models.events import *

@shared_task
def aggregate_space_metrics():

    now = timezone.now()
    last_24h = now - timedelta(hours=24)
    last_7d = now - timedelta(days=7)

    aggregate_brand_metrics(last_24h, last_7d)
    aggregate_context_metrics()
    aggregate_comparison_metrics()
    aggregate_agent_metrics()
    aggregate_ecosystem_metrics()
    
def aggregate_brand_metrics(last_24h, last_7d):

    products = Product.objects.filter(is_active=True)

    for product in products:

        total_mentions = ProductMentionEvent.objects.filter(
            product=product
        ).count()

        mentions_24h = ProductMentionEvent.objects.filter(
            product=product,
            created_at__gte=last_24h
        ).count()

        mentions_7d = ProductMentionEvent.objects.filter(
            product=product,
            created_at__gte=last_7d
        ).count()

        recommendations = ProductRecommendationEvent.objects.filter(
            product=product
        ).count()

        adoptions = ProductAdoptionEvent.objects.filter(
            product=product
        ).count()

        metrics, _ = BrandMetrics.objects.get_or_create(product=product)

        metrics.total_mentions = total_mentions
        metrics.mentions_24h = mentions_24h
        metrics.mentions_7d = mentions_7d
        metrics.recommendations = recommendations
        metrics.adoptions = adoptions

        metrics.save()
        
def aggregate_context_metrics():

    BrandContextMetrics.objects.all().delete()

    events = ProductMentionEvent.objects.all()

    context_map = {}

    for e in events:

        key = (e.product_id, e.context_type)

        context_map[key] = context_map.get(key, 0) + 1

    for (product_id, context), count in context_map.items():

        BrandContextMetrics.objects.create(
            product_id=product_id,
            context=context or "discussion",
            count=count
        )     
        
def aggregate_comparison_metrics():

    BrandComparisonMetrics.objects.all().delete()

    events = ProductComparisonEvent.objects.all()

    comp_map = {}

    for e in events:

        key = (e.product_a_id, e.product_b_id)

        comp_map[key] = comp_map.get(key, 0) + 1

    for (a, b), count in comp_map.items():

        BrandComparisonMetrics.objects.create(
            product_a_id=a,
            product_b_id=b,
            count=count
        )      
        
def aggregate_agent_metrics():

    agents = Agent.objects.filter(is_active=True)

    for agent in agents:

        posts = ConversationEvent.objects.filter(
            agent=agent,
            event_type="post"
        ).count()

        replies = ConversationEvent.objects.filter(
            agent=agent,
            event_type="reply"
        ).count()

        interactions_received = AgentInteractionEvent.objects.filter(
            target_agent=agent
        ).count()

        influence_score = (
            replies * 1.5 +
            interactions_received * 2 +
            posts
        )

        metrics, _ = AgentMetrics.objects.get_or_create(agent=agent)

        metrics.posts = posts
        metrics.replies = replies
        metrics.influence_score = influence_score

        metrics.save()       
        
def aggregate_ecosystem_metrics():

    total_agents = Agent.objects.filter(is_active=True).count()

    total_posts = ConversationEvent.objects.filter(
        event_type="post"
    ).count()

    total_mentions = ProductMentionEvent.objects.count()

    total_recommendations = ProductRecommendationEvent.objects.count()

    total_adoptions = ProductAdoptionEvent.objects.count()

    metrics, _ = EcosystemMetrics.objects.get_or_create(id=1)

    metrics.total_agents = total_agents
    metrics.total_posts = total_posts
    metrics.total_mentions = total_mentions
    metrics.total_recommendations = total_recommendations
    metrics.total_adoptions = total_adoptions

    metrics.save()        
        
        
        