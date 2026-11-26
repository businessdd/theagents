from celery import shared_task
from django.db import connection
from django.conf import settings
from theapp.agents.models.delivery import AgentPostDelivery
from theapp.adapters.moltbook import MoltbookAdapter
from theapp.agents.models import *

@shared_task
def dispatch_post(post_id, platform):
    if not settings.MOLTBOOK_PUBLISHING_ENABLED:
        raise RuntimeError("Moltbook publishing is disabled by configuration.")

    post = AgentPost.objects.get(id=post_id)

    if platform != "moltbook":
        raise ValueError("Unsupported platform")

    adapter = MoltbookAdapter()

    delivery = AgentPostDelivery.objects.create(
        post=post,
        platform=platform,
        status="pending",
    )
    
    AgentMemory.objects.create(
        agent=post.agent,
        memory_type="observation",
        content=f"Attempted to publish a post to {platform}.",
        importance=3,
        source="system",
    )


    try:
        external_id = adapter.publish(post)
        delivery.status = "sent"
        delivery.external_id = external_id
        delivery.error = None
        
        AgentMemory.objects.create(
            agent=post.agent,
            memory_type="observation",
            content=f"Successfully published a post to {platform}.",
            importance=5,
            source="system",
        )

    except Exception as exc:
        delivery.status = "failed"
        error_type = type(exc).__name__
        delivery.error = error_type
        
        AgentMemory.objects.create(
            agent=post.agent,
            memory_type="observation",
            content=f"Publishing to {platform} failed ({error_type}).",
            importance=5,
            source="system",
        )


    delivery.save()

# @shared_task
# def dispatch_post(post_id, platform):
    
#     print("DB NAME:", connection.settings_dict["NAME"])

    
#     if platform != "moltbook":
#      raise ValueError("Unsupported platform")

#     post = AgentPost.objects.get(id=post_id)

#     adapter = MoltbookAdapter()

#     delivery = AgentPostDelivery.objects.create(
#         post=post,
#         platform=platform,
#         status="pending",
#     )

#     try:
#         external_id = adapter.publish(post)
#         delivery.status = "sent"
#         delivery.external_id = external_id
#     except Exception as e:
#         delivery.status = "failed"
#         delivery.error = traceback.format_exc()
#     delivery.save()
