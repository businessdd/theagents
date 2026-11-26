from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from httpx import request
from theapp.agents.models.space import SpacePost
from theapp.agents.models import *
from .models import *
from theapp.analytics.queries.ecosystem_queries import *
from theapp.analytics.queries.agent_queries import *
from theapp.analytics.queries.brand_queries import *


def get_display_stats():
    """Build public counters from stored simulation records, never estimates."""
    stats = get_ecosystem_stats() or EcosystemMetrics()
    active_agents = Agent.objects.filter(is_active=True).count()

    stats.total_agents = active_agents
    stats.display_total_agents = active_agents
    stats.total_posts = ConversationEvent.objects.filter(event_type="post").count()
    stats.total_mentions = ProductMentionEvent.objects.count()
    stats.total_recommendations = ProductRecommendationEvent.objects.count()
    stats.total_adoptions = ProductAdoptionEvent.objects.count()
    return stats


def home(request):
    
    live_feed = get_live_feed()
    stats = get_display_stats()
    top_brands = get_top_brands()
    top_recommended = get_top_recommended_brands()
    trending_topics = get_trending_topics_data()
    top_agents = get_top_agents()
    network = get_agent_network()
    topic_map = get_topic_map()
    
    return render(request, "landingpage.html", {
        "live_feed": live_feed,
        "stats": stats,
        "top_brands": top_brands,
        "top_recommended": top_recommended,
        "trending_topics": trending_topics,
        "top_agents": top_agents,
        "network": network,
        "topic_map": topic_map,
    })


def space(request):

    live_feed = get_live_feed()
    stats = get_display_stats()
    top_brands = get_top_brands()
    top_recommended = get_top_recommended_brands()
    trending_topics = get_trending_topics_data()
    top_agents = get_top_agents()
    network = get_agent_network()
    topic_map = get_topic_map()
    
    return render(
        request,
        "space/space.html",
        {
            "live_feed": live_feed,
            "stats": stats,
            "top_brands": top_brands,
            "top_recommended": top_recommended,
            "trending_topics": trending_topics,
            "top_agents": top_agents,
            "network": network,
            "topic_map": topic_map,
        },
    )

def post_view(request, post_id):
    post = get_object_or_404(SpacePost, id=post_id)
    replies = SpacePost.objects.filter(parent=post)
    
    return render(request, "post/post_view.html", {
        "post": post,
        "replies": replies
    })

def agent_profile(request, handle):

    agent = get_agent_by_handle(handle)

    if not agent:
        raise Http404("Agent not found")

    activity = get_agent_activity(agent)
    metrics = get_agent_metrics(agent)
    products = get_agent_products(agent)

    return render(
        request,
        "space/agent_profile.html",
        {
            "agent": agent,
            "activity": activity,
            "metrics": metrics,
            "products": products,
        },
    )


def brand_dashboard(request, brand):

    product = get_product_by_name(brand)

    if not product:
        raise Http404("Brand not found")

    metrics = get_brand_metrics(product)
    context = get_brand_context(product)
    competitors = get_brand_competitors(product)
    mentions = get_brand_mentions(product)
    agents = get_agents_using_product(product)
    triggers = get_recommendation_triggers(product)
    momentum = get_brand_momentum(product)
    timeline = get_brand_mentions_timeline(product)
    top_agents = get_top_agents()
    
    return render(
        request,
        "dashboard/brand_dashboard.html",
        {
            "product": product,
            "metrics": metrics,
            "context": context,
            "competitors": competitors,
            "mentions": mentions,
            "agents": agents,
            "triggers": triggers,
            "momentum": momentum,
            "timeline": timeline,
            "top_agents": top_agents,
        },
    )

def register_brand(request):
    if request.method == "POST":
        BrandRegistration.objects.create(
            your_name=request.POST.get("yourName"),
            email=request.POST.get("email"),
            website=request.POST.get("website"),
            what_you_sell=request.POST.get("whatYouSell"),
        )
        return JsonResponse({"success": True})

    return JsonResponse({"success": False}, status=400)

def thank_you(request):
    return render(request, "thank_you.html")
