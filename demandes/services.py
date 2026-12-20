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


def changer_statut(demande, nouveau_statut):
    if nouveau_statut not in TRANSITIONS[demande.statut]:
        raise TransitionInterdite(
            f"La transition de {demande.statut} à {nouveau_statut} est interdite"
        )
    demande.statut = nouveau_statut
    demande.save()
    return demande
