from django.urls import path

from web import views

urlpatterns = [
    path("connexion", views.connexion, name="connexion"),
    path("demandes", views.liste_demandes, name="liste_demandes"),
]
