from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import logout, login, authenticate
from django.contrib.auth.decorators import login_required
# pyrefly: ignore[missing-import]
from django.contrib import messages
from .forms import UserProfileForm
from .models import Profile


@login_required(login_url='login')
def index(request):
    return redirect("surveys:user_survey_list")


def login_page(request):
    if request.user.is_authenticated:
        return redirect('index')

    if request.method == "POST":
        try:
            username = request.POST.get('username')
            password = request.POST.get('password')
            user_obj = User.objects.filter(username=username)
            if not user_obj.exists():
                messages.error(request, "Username not found")
                return redirect('login')
            user_obj = authenticate(username=username, password=password)
            if user_obj:
                login(request, user_obj)
                return redirect('index')
            messages.error(request, "Wrong Password")
            return redirect('login')
        except Exception:
            messages.error(request, "Something went wrong")
            return redirect('login')
    return render(request, "accounts/login.html")


def custom_logout(request):
    logout(request)
    return redirect('login')


def _get_user_role(user):
    if user.is_superuser:
        return "Superuser"
    groups = list(user.groups.values_list("name", flat=True))
    if groups:
        return ", ".join(groups)
    return "User"


@login_required(login_url='login')
def profile_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('profile')
    else:
        form = UserProfileForm(instance=request.user)

    is_admin = request.user.is_superuser or request.user.groups.filter(name="Admin").exists()

    return render(request, "accounts/profile.html", {
        "form": form,
        "role": _get_user_role(request.user),
        "is_admin": is_admin,
    })
