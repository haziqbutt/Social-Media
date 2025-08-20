from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from django.conf import settings
from posts.models import Like, Comment
from friends.models import FriendRequest
from .models import Notification

def create_notification(recipient, actor, verb, target):
    if recipient == actor:
        return
    Notification.objects.create(
        recipient=recipient,
        actor=actor,
        verb=verb,
        target_ct=ContentType.objects.get_for_model(target.__class__),
        target_id=target.id
    )

@receiver(post_save, sender=Like)
def like_notification(sender, instance, created, **kwargs):
    if created:
        create_notification(recipient=instance.post.author, actor=instance.user, verb='liked', target=instance.post)

@receiver(post_save, sender=Comment)
def comment_notification(sender, instance, created, **kwargs):
    if created:
        create_notification(recipient=instance.post.author, actor=instance.author, verb='commented', target=instance.post)

@receiver(post_save, sender=FriendRequest)
def friend_request_notification(sender, instance, created, **kwargs):
    if created and instance.status == 'pending':
        create_notification(recipient=instance.to_user, actor=instance.from_user, verb='friend_request', target=instance)

