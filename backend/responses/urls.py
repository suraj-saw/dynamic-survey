from django.urls import path
from . import views

app_name = "responses"

urlpatterns = [
    path("<int:pk>/fill/", views.survey_fill, name="survey_fill"),
    path("analyze/", views.analytics, name="analytics"),
    path("<int:pk>/analyze/", views.survey_analytics, name="survey_analytics"),
]
