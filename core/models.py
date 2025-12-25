from django.db import models

class Enquiry(models.Model):
    name = models.CharField(max_length=200, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name or 'Anonymous'} — {self.email or ''}"


def service_image_upload_path(instance, filename):
    # media/services/<id>-<filename>
    return f"services/{instance.id or 'new'}-{filename}"

class ServiceImage(models.Model):
    label = models.CharField(max_length=255, blank=True)
    image = models.ImageField(upload_to='services/')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.label or f"Image {self.id}"
