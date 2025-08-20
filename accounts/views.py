from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from .forms import SignUpForm, ProfileForm
from .models import User

class SignUpView(View):
    def get(self, request):
        return render(request, 'signup.html', {'form': SignUpForm()})
    def post(self, request):
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome to JoinX!")
            return redirect('home')
        return render(request, 'signup.html', {'form': form})

class SignInView(LoginView):
    template_name = 'login.html'

class SignOutView(LogoutView):
    next_page = 'accounts:login'

@login_required
def profile(request, username):
    user = get_object_or_404(User, username=username)
    return render(request, 'profile.html', {'profile_user': user})

@login_required
def profile_edit(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect(request.user.get_absolute_url())
    else:
        form = ProfileForm(instance=request.user)
    return render(request, 'profile_edit.html', {'form': form})
