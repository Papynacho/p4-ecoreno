from django.urls import path

from web import views

urlpatterns = [
    path("connexion", views.connexion, name="connexion"),
]
