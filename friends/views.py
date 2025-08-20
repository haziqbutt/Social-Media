from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db.models import Q
from .models import FriendRequest
from .utils import friends_of

User = get_user_model()

@login_required
def send_request(request, username):
    to_user = get_object_or_404(User, username=username)
    if to_user == request.user:
        messages.error(request, "You cannot friend yourself.")
        return redirect(to_user.get_absolute_url())
    FriendRequest.objects.get_or_create(from_user=request.user, to_user=to_user)
    messages.success(request, "Friend request sent.")
    return redirect(to_user.get_absolute_url())

@login_required
def accept_request(request, pk):
    fr = get_object_or_404(FriendRequest, pk=pk, to_user=request.user, status='pending')
    fr.accept()
    messages.success(request, "Friend request accepted.")
    return redirect('friends:requests')

@login_required
def decline_request(request, pk):
    fr = get_object_or_404(FriendRequest, pk=pk, to_user=request.user, status='pending')
    fr.decline()
    messages.info(request, "Friend request declined.")
    return redirect('friends:requests')

@login_required
def requests_list(request):
    incoming = FriendRequest.objects.filter(to_user=request.user, status='pending')
    outgoing = FriendRequest.objects.filter(from_user=request.user, status='pending')
    return render(request, 'request.html', {'incoming': incoming, 'outgoing': outgoing})

@login_required
def suggestions(request):
    exclude_ids = {request.user.id}
    exclude_ids |= set(friends_of(request.user).values_list('id', flat=True))
    exclude_ids |= set(FriendRequest.objects.filter(from_user=request.user).values_list('to_user_id', flat=True))
    exclude_ids |= set(FriendRequest.objects.filter(to_user=request.user).values_list('from_user_id', flat=True))
    users = User.objects.exclude(id__in=exclude_ids)[:20]
    return render(request, 'suggestions.html', {'users': users})

def friend_search(request):
    q = (request.GET.get("q") or "").strip()
    results = []
    if q:
        handle = q.lstrip("@")
        if handle.isdigit():
            results = User.objects.filter(id=int(handle))
        else:
            results = User.objects.filter(
                Q(username__icontains=handle) |
                Q(first_name__icontains=q) |
                Q(last_name__icontains=q)
            )[:25]
    return render(request, "search_results.html", {"q": q, "results": results})