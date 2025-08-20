from django.urls import path
from .views import SignUpView, SignInView, SignOutView, profile, profile_edit

app_name = 'accounts'

urlpatterns = [
    path('signup/', SignUpView.as_view(), name='signup'),
    path('login/', SignInView.as_view(), name='login'),
    path('logout/', SignOutView.as_view(), name='logout'),
    path('profile/edit/', profile_edit, name='profile_edit'),
    path('<str:username>/', profile, name='profile'),
]
