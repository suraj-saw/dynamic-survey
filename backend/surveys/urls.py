from django.urls import path
from . import views

app_name = "surveys"

urlpatterns = [
    path("", views.user_survey_list, name="user_survey_list"),
    path("manage/", views.admin_survey_list, name="admin_survey_list"),
    path("manage/create/", views.admin_survey_create, name="admin_survey_create"),
    path("manage/<int:pk>/questions/", views.admin_survey_questions, name="admin_survey_questions"),
    path("manage/<int:pk>/questions/<int:question_id>/edit/", views.admin_question_edit, name="admin_question_edit"),
    path("manage/<int:pk>/questions/reorder/", views.admin_question_reorder, name="admin_question_reorder"),
    path("manage/<int:pk>/questions/<int:question_id>/delete/", views.admin_question_delete, name="admin_question_delete"),
    path("manage/<int:pk>/toggle/", views.admin_survey_toggle, name="admin_survey_toggle"),
    path("manage/<int:pk>/delete/", views.admin_survey_delete, name="admin_survey_delete"),
]
