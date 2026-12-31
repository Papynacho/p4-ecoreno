from django.shortcuts import render


def connexion(request):
    contexte = {"titre": "Connexion"}
    return render(request, "web/connexion.html", contexte)
