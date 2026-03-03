from django.urls import path
from . import views

app_name = "survey"
urlpatterns = [
    path("", views.home, name="home"),
    path("join/", views.join, name="join"),
    path("survey/", views.survey, name="survey"),
    path("status/", views.status, name="status"),
    path("winner/", views.winner_public, name="winner_public"),
]
