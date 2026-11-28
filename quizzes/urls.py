from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("quiz/new/", views.quiz_create, name="quiz_create"),
    path("quiz/<int:pk>/", views.quiz_detail, name="quiz_detail"),
    path("quiz/<int:pk>/delete/", views.quiz_delete, name="quiz_delete"),
    path("quiz/<int:pk>/play/", views.quiz_play, name="quiz_play"),
    path("quiz/<int:pk>/submit/", views.quiz_submit, name="quiz_submit"),
    path("results/<int:pk>/", views.result, name="result"),
    path("leaderboard/", views.leaderboard, name="leaderboard"),
    path("profile/", views.profile, name="profile"),
]
