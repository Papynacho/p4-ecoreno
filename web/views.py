from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from demandes.services import (
    IdentifiantsInvalides,
    lister_demandes,
    verifier_identifiants,
)


def connexion(request):
    if request.method == "POST":
        try:
            utilisateur = verifier_identifiants(
                request.POST["email"], request.POST["mot_de_passe"]
            )
        except IdentifiantsInvalides as erreur:
            return render(request, "web/connexion.html", {"erreur": str(erreur)})
        login(request, utilisateur)
        return redirect("liste_demandes")
    return render(request, "web/connexion.html")


@login_required
def liste_demandes(request):
    demandes = lister_demandes(
        statut=request.GET.get("statut"),
        type_renovation=request.GET.get("type"),
    )
    return render(request, "web/liste_demandes.html", {"demandes": demandes})
