from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse

def user_avatar_path(instance, filename):
    return f"avatars/{instance.username}/{filename}"

class User(AbstractUser):
    email = models.EmailField(unique=True)
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to=user_avatar_path, blank=True, null=True)

    REQUIRED_FIELDS = ['email']

    def get_absolute_url(self):
        return reverse('accounts:profile', args=[self.username])
