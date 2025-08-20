from django.urls import path
from .views import feed, PostDetailView, post_create, post_delete, like_toggle, comment_add

app_name = 'posts'

urlpatterns = [
    path('', feed, name='home'),
    path('create/', post_create, name='create'),
    path('<int:pk>/', PostDetailView.as_view(), name='detail'),
    path('<int:pk>/delete/', post_delete, name='delete'),
    path('<int:pk>/like-toggle/', like_toggle, name='like_toggle'),
    path('<int:pk>/comment/', comment_add, name='comment_add'),
]
