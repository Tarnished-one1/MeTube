from django.db import models
from django.conf import settings

class Users(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tube')
    description = models.TextField(max_length=100, blank=True, null=True)
    channel = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        indexes = [models.Index(fields=["user", "-updated_at"])]

    def _str__ (self):
        return self.title or f"Chat {self.pk}"

    