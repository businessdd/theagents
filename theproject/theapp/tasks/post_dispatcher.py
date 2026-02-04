import traceback
from celery import shared_task
from django.db import connection
from theapp.agents.models.post import AgentPost
from theapp.agents.models.delivery import AgentPostDelivery
from theapp.adapters.moltbook import MoltbookAdapter


@shared_task
def dispatch_post(post_id, platform):
    post = AgentPost.objects.get(id=post_id)

    if platform != "moltbook":
        raise ValueError("Unsupported platform")

    adapter = MoltbookAdapter()

    delivery = AgentPostDelivery.objects.create(
        post=post,
        platform=platform,
        status="pending",
    )

    try:
        external_id = adapter.publish(post)
        delivery.status = "sent"
        delivery.external_id = external_id
        delivery.error = None
    except Exception:
        delivery.status = "failed"
        delivery.error = traceback.format_exc()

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
