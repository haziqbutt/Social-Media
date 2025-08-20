from django.db.models import Q
from django.contrib.auth import get_user_model
from .models import FriendRequest
User = get_user_model()

def friends_of(user):
    accepted = FriendRequest.objects.filter(
        Q(from_user=user, status='accepted') | Q(to_user=user, status='accepted')
    )
    ids = set()
    for fr in accepted:
        ids.add(fr.from_user_id if fr.to_user_id == user.id else fr.to_user_id)
    return User.objects.filter(id__in=ids)
