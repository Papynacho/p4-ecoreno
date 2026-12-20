import pytest

from demandes.models import Statut
from demandes.services import MontantRequis, TransitionInterdite, changer_statut


@pytest.mark.django_db
def test_recue_en_qualification_success(demande_for_test):
    changer_statut(demande_for_test, Statut.EN_QUALIFICATION)
    demande_for_test.refresh_from_db()
    assert demande_for_test.statut == Statut.EN_QUALIFICATION


@pytest.mark.django_db
def test_recue_terminee_fail(demande_for_test):
    with pytest.raises(TransitionInterdite):
        changer_statut(demande_for_test, Statut.TERMINEE)
    demande_for_test.refresh_from_db()
    assert demande_for_test.statut == Statut.RECUE


@pytest.mark.django_db
def test_terminee_en_qualification_fail(demande_for_test):
    demande_for_test.statut = Statut.TERMINEE
    demande_for_test.save()
    demande_for_test.refresh_from_db()
    with pytest.raises(TransitionInterdite):
        changer_statut(demande_for_test, Statut.EN_QUALIFICATION)
    assert demande_for_test.statut == Statut.TERMINEE


@pytest.mark.django_db
def test_en_qualification_vers_devis_envoye_fail(demande_for_test):
    demande_for_test.montant_estime = None
    demande_for_test.statut = Statut.EN_QUALIFICATION
    demande_for_test.save()
    demande_for_test.refresh_from_db()
    with pytest.raises(MontantRequis):
        changer_statut(demande_for_test, Statut.DEVIS_ENVOYE)
        demande_for_test.refresh_from_db()
    assert demande_for_test.statut == Statut.EN_QUALIFICATION


@pytest.mark.django_db
def test_en_qualification_vers_devis_envoye_success(demande_for_test):
    demande_for_test.statut = Statut.EN_QUALIFICATION
    demande_for_test.save()
    demande_for_test.refresh_from_db()
    changer_statut(demande_for_test, Statut.DEVIS_ENVOYE)
    demande_for_test.refresh_from_db()
    assert demande_for_test.statut == Statut.DEVIS_ENVOYE
