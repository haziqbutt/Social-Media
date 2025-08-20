from django.urls import path
from .views import list_notifications, mark_read, mark_all_read

app_name = 'notifications'
urlpatterns = [
    path('', list_notifications, name='list'),
    path('read/<int:pk>/', mark_read, name='mark_read'),
    path('read-all/', mark_all_read, name='mark_all_read'),
]
