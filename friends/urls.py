from django.urls import path
from .views import send_request, accept_request, decline_request, requests_list, suggestions,friend_search

app_name = 'friends'

urlpatterns = [
    path('requests/', requests_list, name='requests'),
    path('suggestions/', suggestions, name='suggestions'),
    path("search/", friend_search, name="search"),
    path('send/<str:username>/', send_request, name='send'),
    path('accept/<int:pk>/', accept_request, name='accept'),
    path('decline/<int:pk>/', decline_request, name='decline'),
]
