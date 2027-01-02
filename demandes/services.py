from decimal import Decimal

from django.contrib.auth import authenticate
from django.utils import timezone
from rest_framework.authtoken.models import Token

from accounts.models import Role, User
from demandes.models import Demande, Statut, TypeRenovation

TRANSITIONS = {
    Statut.RECUE: {Statut.EN_QUALIFICATION},
    Statut.EN_QUALIFICATION: {Statut.DEVIS_ENVOYE, Statut.REFUSEE},
    Statut.DEVIS_ENVOYE: {Statut.PLANIFIEE, Statut.REFUSEE},
    Statut.PLANIFIEE: {Statut.TERMINEE},
    Statut.TERMINEE: set(),
    Statut.REFUSEE: set(),
}

STATUTS_FINAUX = {statut for statut, suivants in TRANSITIONS.items() if not suivants}

# Once PLANIFIEE, the quote is considered accepted: no more changes allowed
STATUTS_NON_MODIFIABLES = {Statut.PLANIFIEE, Statut.TERMINEE, Statut.REFUSEE}

# Only these fields can be modified.
CHAMPS_MODIFIABLES = {"description", "type_renovation", "montant_estime"}

# Base amount defined for each TypeRenovation, except AUTRE.
BAREME_MONTANT = {
    TypeRenovation.ISOLATION: Decimal("500.00"),
    TypeRenovation.CHAUFFAGE: Decimal("500.00"),
    TypeRenovation.VENTILATION: Decimal("500.00"),
    TypeRenovation.MENUISERIES: Decimal("500.00"),
    TypeRenovation.AUTRE: None,
}


class TransitionInterdite(Exception):
    """Raised when a status change, a modification or a deletion is not allowed by the workflow."""


class MontantRequis(Exception):
    """Raised when a quote would be sent or kept without an estimated amount."""


class NonAutorise(Exception):
    """Raised when a user lacks the rights for the requested action."""


class IdentifiantsInvalides(Exception):
    """Raised when the email or the password is incorrect."""


def changer_statut(demande, nouveau_statut: Statut, utilisateur):
    if utilisateur.role != Role.ADMIN and demande.employe_id != utilisateur.pk:
        raise NonAutorise(
            f"Vous n'avez pas l'autorisation de modifier cette demande :  {demande.reference}"
        )
    if nouveau_statut not in TRANSITIONS[demande.statut]:
        raise TransitionInterdite(
            f"La transition de {demande.statut} à {nouveau_statut} est interdite"
        )
    if nouveau_statut == Statut.DEVIS_ENVOYE and demande.montant_estime is None:
        raise MontantRequis(
            "Un montant est requis pour la transition vers Devis Envoyé"
        )
    if nouveau_statut == Statut.EN_QUALIFICATION and demande.montant_estime is None:
        demande.montant_estime = BAREME_MONTANT[demande.type_renovation]

    demande.statut = nouveau_statut
    demande.save()
    return demande


def changer_assignation(demande, nouvel_employe, utilisateur):
    if utilisateur.role != Role.ADMIN:
        raise NonAutorise(
            f"Vous n'avez pas l'autorisation de réassigner cette demande :  {demande.reference}"
        )
    demande.employe = nouvel_employe
    demande.save()
    return demande


def supprimer_demande(demande, utilisateur):
    if utilisateur.role != Role.ADMIN:
        raise NonAutorise(
            f"Vous n'avez pas l'autorisation de supprimer cette demande :  {demande.reference} - Contacter l'administrateur"
        )
    if demande.statut in STATUTS_FINAUX:
        raise TransitionInterdite(
            "Action interdite - Une demande en statut Terminé ou Refusé ne peut être supprimée"
        )
    demande.delete()


def creer_demande(client, description, type_renovation, utilisateur):
    # Determine reference number
    prefixe = timezone.now().strftime("%Y-%m")
    derniere = (
        Demande.objects.filter(reference__startswith=f"{prefixe}-")
        .order_by("-reference")
        .first()
    )
    if derniere is None:
        numero = 1
    else:
        numero = int(derniere.reference[-4:]) + 1
    reference = f"{prefixe}-{numero:04d}"

    # Create the demande
    demande = Demande.objects.create(
        reference=reference,
        description=description,
        type_renovation=type_renovation,
        client=client,
        employe=utilisateur,
    )
    return demande


def modifier_demande(demande, utilisateur, **champs):
    if utilisateur.role != Role.ADMIN and demande.employe_id != utilisateur.pk:
        raise NonAutorise(
            f"Vous n'avez pas l'autorisation de modifier cette demande :  {demande.reference}"
        )
    if demande.statut in STATUTS_NON_MODIFIABLES:
        raise TransitionInterdite(
            f"Une demande en statut {demande.statut} ne peut être modifiée"
        )
    interdits = champs.keys() - CHAMPS_MODIFIABLES
    if interdits:
        raise ValueError(f"Champs non modifiables : {sorted(interdits)}")
    if (
        demande.statut == Statut.DEVIS_ENVOYE
        and "montant_estime" in champs
        and champs["montant_estime"] is None
    ):
        raise MontantRequis(
            "Le montant ne peut pas être supprimé d'une demande en statut Devis envoyé"
        )
    # Apply each requested field to the demande
    for nom, valeur in champs.items():
        setattr(demande, nom, valeur)
    demande.save()
    return demande


def lister_employes(utilisateur):
    if utilisateur.role != Role.ADMIN:
        raise NonAutorise("Vous n'avez pas l'autorisation de lister les employés")
    return User.objects.order_by("nom")


def verifier_identifiants(email, mot_de_passe):
    """Return the user matching the credentials, or raise IdentifiantsInvalides."""
    utilisateur = authenticate(username=email, password=mot_de_passe)
    if utilisateur is None:
        raise IdentifiantsInvalides("Email ou mot de passe incorrect")
    return utilisateur


def se_connecter(email, mot_de_passe):
    utilisateur = verifier_identifiants(email, mot_de_passe)
    token, _ = Token.objects.get_or_create(user=utilisateur)
    return token.key


def lister_demandes(statut=None, type_renovation=None):
    """Return the demandes matching the optional statut and type filters."""
    queryset = Demande.objects.select_related("client", "employe")
    if statut:
        queryset = queryset.filter(statut=statut)
    if type_renovation:
        queryset = queryset.filter(type_renovation=type_renovation)
    return queryset.order_by("-reference")
