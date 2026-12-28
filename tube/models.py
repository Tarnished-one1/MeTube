from django.db import models
from django.conf import settings
from django.core.validators import FileExtensionValidator

class Users(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tube')
    description = models.TextField(max_length=100, blank=True, null=True)
    channel = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        indexes = [models.Index(fields=["user", "-updated_at"])]

    def __str__ (self):
        return self.title or f"Chat {self.pk}"


class Subscribtions(models.Model):
    subscriber = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='subscribtions')
    channel = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='subscribers')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["subscriber", "channel"], name="one_subscriber_per_user_channel"),
            models.CheckConstraint(condition=~models.Q(subscriber=models.F('channel')), name="no_self_subscription"),
        ]


class Video(models.Model):
    uploader = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='video')
    title = models.CharField(max_length=100)
    description = models.TextField(max_length=5000, blank=True)
    video = models.FileField(upload_to='video/', validators=[FileExtensionValidator(['mp4', 'webm'])])
    thumbnail = models.ImageField(upload_to='thumbnail/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    views = models.PositiveBigIntegerField(default=0)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return self.title


class Reaction(models.Model):
    LIKE, DISLIKE = 1, -1

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name='reactions')
    value = models.SmallIntegerField(choices=[(LIKE, 'Like'), (DISLIKE, 'Dislike')])

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'video'], name='one_reaction_per_user_video')   
        ]


class Comment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name='comments')
    text = models.TextField(max_length=1000)
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, related_name='replies')
    deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class CommentReaction(models.Model):
    LIKE, DISLIKE = 1, -1
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name='comments')
    value = models.SmallIntegerField(choices=[(LIKE, 'Like'), (DISLIKE, 'Dislike')])

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'comment'], name='reactions_on_comments')   
        ]
    
