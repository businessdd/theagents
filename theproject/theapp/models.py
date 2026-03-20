from django.db import models

# Create your models here.

class BrandRegistration(models.Model):
    brand_name = models.CharField(max_length=255, blank=True, null=True)
    your_name = models.CharField(max_length=255, blank=True, null=True)
    email = models.EmailField(default="youremail@gmail.com")
    website = models.URLField()
    what_you_sell = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        if self.brand_name:
            return str(self.brand_name)
        if self.your_name:
            return str(self.your_name)
        return f"BrandRegistration #{self.pk or 'new'}"