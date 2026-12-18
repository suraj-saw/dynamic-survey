
# pyrefly: ignore[missing-import]
from django.urls import path
from .views import *

urlpatterns = [
    path('', index, name='index'),
    path('login/' , login_page, name='login'),
    path('logout/', custom_logout, name="logout"),
    path('profile/', profile_view, name='profile'),
]