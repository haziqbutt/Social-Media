from django.urls import path
from .views import chat_view

app_name = 'directmessages'
urlpatterns = [
    path('chat/<str:username>/', chat_view, name='chat'),
]
