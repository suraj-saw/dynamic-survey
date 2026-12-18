from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import logout, login, authenticate
from django.contrib.auth.decorators import login_required
# pyrefly: ignore[missing-import]
from django.contrib import messages


@login_required(login_url='login')
def index(request):
    return render(request, "index.html")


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
