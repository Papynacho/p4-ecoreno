from accounts.models import Role
from demandes.models import Statut

TRANSITIONS = {
    Statut.RECUE: {Statut.EN_QUALIFICATION},
    Statut.EN_QUALIFICATION: {Statut.DEVIS_ENVOYE, Statut.REFUSEE},
    Statut.DEVIS_ENVOYE: {Statut.PLANIFIEE, Statut.REFUSEE},
    Statut.PLANIFIEE: {Statut.TERMINEE},
    Statut.TERMINEE: set(),
    Statut.REFUSEE: set(),
}


class TransitionInterdite(Exception):
    """Raised when a status transition is not allowed by the workflow."""


class MontantRequis(Exception):
    """Raised when a transition from EN_QUALIFICATION to DEVIS_ENVOYE has no amount in montant_estime."""


class NonAutorise(Exception):
    """Raised when a user lacks the rights for the requested action."""


def changer_statut(demande, nouveau_statut, utilisateur):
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
