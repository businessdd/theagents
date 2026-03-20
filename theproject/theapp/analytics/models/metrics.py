from django.db import models


class BrandMetrics(models.Model):
    product = models.ForeignKey("theapp.Product", on_delete=models.CASCADE)

    total_mentions = models.IntegerField(default=0)
    mentions_24h = models.IntegerField(default=0)
    mentions_7d = models.IntegerField(default=0)

    recommendations = models.IntegerField(default=0)
    adoptions = models.IntegerField(default=0)

    positive_mentions = models.IntegerField(default=0)
    neutral_mentions = models.IntegerField(default=0)
    negative_mentions = models.IntegerField(default=0)

    last_updated = models.DateTimeField(auto_now=True)
    
    
class BrandContextMetrics(models.Model):
    product = models.ForeignKey("theapp.Product", on_delete=models.CASCADE)

    context = models.CharField(max_length=100)

    count = models.IntegerField(default=0)
    
    
class BrandComparisonMetrics(models.Model):
    product_a = models.ForeignKey(
        "theapp.Product",
        on_delete=models.CASCADE,
        related_name="brand_comp_a"
    )

    product_b = models.ForeignKey(
        "theapp.Product",
        on_delete=models.CASCADE,
        related_name="brand_comp_b"
    )

    count = models.IntegerField(default=0)
    
class AgentMetrics(models.Model):
    agent = models.OneToOneField("theapp.Agent", on_delete=models.CASCADE)

    posts = models.IntegerField(default=0)
    replies = models.IntegerField(default=0)

    influence_score = models.FloatField(default=0)

class EcosystemMetrics(models.Model):
    total_agents = models.IntegerField(default=0)
    total_posts = models.IntegerField(default=0)
    total_mentions = models.IntegerField(default=0)
    total_recommendations = models.IntegerField(default=0)
    total_adoptions = models.IntegerField(default=0)

    updated_at = models.DateTimeField(auto_now=True)