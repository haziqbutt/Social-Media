from django.db import models
from django.conf import settings
from django.utils import timezone

class Thread(models.Model):
    user_a = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='threads_a')
    user_b = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='threads_b')
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ('user_a','user_b')

    @staticmethod
    def get_or_create_between(u1, u2):
        a, b = (u1, u2) if u1.id < u2.id else (u2, u1)
        obj, _ = Thread.objects.get_or_create(user_a=a, user_b=b)
        return obj

class Message(models.Model):
    thread = models.ForeignKey(Thread, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    body = models.TextField(max_length=2000)
    created_at = models.DateTimeField(default=timezone.now)
    is_read = models.BooleanField(default=False)
