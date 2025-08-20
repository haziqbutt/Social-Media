from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render
from django.contrib.auth import get_user_model
from .models import Thread

User = get_user_model()

@login_required
def chat_view(request, username):
    other = get_object_or_404(User, username=username)
    thread = Thread.get_or_create_between(request.user, other)
    return render(request, 'directmessages/chat.html', {'other': other, 'thread': thread})
