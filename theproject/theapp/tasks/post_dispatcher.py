from celery import shared_task
from theapp.agents.models.post import AgentPost
from theapp.agents.models.delivery import AgentPostDelivery
from theapp.adapters.moltbook import MoltbookAdapter

@shared_task
def dispatch_post(post_id, platform):
    
    if platform != "moltbook":
     raise ValueError("Unsupported platform")

    post = AgentPost.objects.get(id=post_id)

    adapter = MoltbookAdapter()

    delivery, _ = AgentPostDelivery.objects.get_or_create(
        post=post,
        platform=platform,
        defaults={"status": "pending"},
    )

    try:
        external_id = adapter.publish(post)
        delivery.status = "sent"
        delivery.external_id = external_id
    except Exception as e:
        delivery.status = "failed"
        delivery.error = str(e)

    delivery.save()
