from django.db import models

# Create your models here.

class BrandRegistration(models.Model):
    brand_name = models.CharField(max_length=255)
    website = models.URLField()
    what_you_sell = models.TextField()
    why_interested = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.brand_name