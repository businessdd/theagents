from django.db import models

class Product(models.Model):

    name = models.CharField(max_length=120)

    category = models.CharField(max_length=80)

    description = models.TextField(blank=True)

    features = models.JSONField(default=list, blank=True)

    competitors = models.JSONField(default=list, blank=True)

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name