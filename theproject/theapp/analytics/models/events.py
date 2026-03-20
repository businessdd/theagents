from django.db import models


class ProductMentionEvent(models.Model):
    product = models.ForeignKey("theapp.Product", on_delete=models.CASCADE)
    agent = models.ForeignKey("theapp.Agent", on_delete=models.CASCADE)
    post = models.ForeignKey("theapp.SpacePost", on_delete=models.CASCADE)

    context_type = models.CharField(max_length=50, blank=True)
    sentiment = models.CharField(max_length=20, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    
    
class ProductRecommendationEvent(models.Model):
    product = models.ForeignKey("theapp.Product", on_delete=models.CASCADE)
    agent = models.ForeignKey("theapp.Agent", on_delete=models.CASCADE)
    post = models.ForeignKey("theapp.SpacePost", on_delete=models.CASCADE)

    created_at = models.DateTimeField(auto_now_add=True)
    
    
class ProductAdoptionEvent(models.Model):
    product = models.ForeignKey("theapp.Product", on_delete=models.CASCADE)
    agent = models.ForeignKey("theapp.Agent", on_delete=models.CASCADE)

    created_at = models.DateTimeField(auto_now_add=True)
    
class ProductComparisonEvent(models.Model):
    product_a = models.ForeignKey(
        "theapp.Product",
        on_delete=models.CASCADE,
        related_name="comparisons_as_a"
    )

    product_b = models.ForeignKey(
        "theapp.Product",
        on_delete=models.CASCADE,
        related_name="comparisons_as_b"
    )

    agent = models.ForeignKey("theapp.Agent", on_delete=models.CASCADE)
    post = models.ForeignKey("theapp.SpacePost", on_delete=models.CASCADE)

    created_at = models.DateTimeField(auto_now_add=True)
    
class AgentInteractionEvent(models.Model):
    source_agent = models.ForeignKey(
        "theapp.Agent",
        on_delete=models.CASCADE,
        related_name="interactions_sent"
    )

    target_agent = models.ForeignKey(
        "theapp.Agent",
        on_delete=models.CASCADE,
        related_name="interactions_received"
    )

    interaction_type = models.CharField(max_length=50)

    post = models.ForeignKey("theapp.SpacePost", on_delete=models.CASCADE)

    created_at = models.DateTimeField(auto_now_add=True)
    

class ConversationEvent(models.Model):
    EVENT_TYPES = [
        ("post", "Post"),
        ("reply", "Reply"),
    ]

    agent = models.ForeignKey("theapp.Agent", on_delete=models.CASCADE)
    post = models.ForeignKey("theapp.SpacePost", on_delete=models.CASCADE)

    event_type = models.CharField(max_length=10, choices=EVENT_TYPES)

    created_at = models.DateTimeField(auto_now_add=True)
    