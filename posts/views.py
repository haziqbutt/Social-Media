from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import  DetailView
from django.contrib import messages
from .models import Post, Like
from .forms import PostForm, CommentForm
from friends.utils import friends_of
from django.db.models import Q

# class HomeView(ListView):
#     template_name = 'home.html'
#     model = Post
#     context_object_name = 'posts'
#     paginate_by = 20
@login_required
def feed(request):
    friends = friends_of(request.user)  # QuerySet of users
    posts = Post.objects.filter(
        Q(author__in=friends) | Q(author=request.user)
    ).order_by('-created_at')  # <-- if your field is 'created' change to '-created'
    return render(request, 'home.html', {'posts': posts})

class PostDetailView(DetailView):
    model = Post
    template_name = 'details.html'
    context_object_name = 'post'

@login_required
def post_create(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, "Posted!")
            return redirect('home')
    else:
        form = PostForm()
    return render(request, 'create.html', {'form': form})

@login_required
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    if request.method == 'POST':
        post.delete()
        messages.success(request, "Post deleted.")
        return redirect('home')
    return render(request, 'confirm_delete.html', {'post': post})

@login_required
def like_toggle(request, pk):
    post = get_object_or_404(Post, pk=pk)
    like, created = Like.objects.get_or_create(post=post, user=request.user)
    if not created:
        like.delete()
        messages.info(request, "Unliked.")
    else:
        messages.success(request, "Liked.")
    return redirect(post.get_absolute_url())

@login_required
def comment_add(request, pk):
    post = get_object_or_404(Post, pk=pk)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            c = form.save(commit=False)
            c.post = post
            c.author = request.user
            c.save()
            messages.success(request, "Comment added.")
            return redirect(post.get_absolute_url())
    else:
        form = CommentForm()
    return render(request, 'comment_add.html', {'form': form, 'post': post})
