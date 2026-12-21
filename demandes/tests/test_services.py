from decimal import Decimal

import pytest

from demandes.models import Demande, Statut, TypeRenovation
from demandes.services import (
    MontantRequis,
    NonAutorise,
    TransitionInterdite,
    changer_assignation,
    changer_statut,
    supprimer_demande,
)


@pytest.mark.django_db
def test_recue_en_qualification_success(demande_for_test, employe_for_test):
    changer_statut(demande_for_test, Statut.EN_QUALIFICATION, employe_for_test)
    demande_for_test.refresh_from_db()
    assert demande_for_test.statut == Statut.EN_QUALIFICATION


@pytest.mark.django_db
def test_recue_terminee_fail(demande_for_test, employe_for_test):
    with pytest.raises(TransitionInterdite):
        changer_statut(demande_for_test, Statut.TERMINEE, employe_for_test)
    demande_for_test.refresh_from_db()
    assert demande_for_test.statut == Statut.RECUE


@pytest.mark.django_db
def test_terminee_en_qualification_fail(demande_for_test, employe_for_test):
    demande_for_test.statut = Statut.TERMINEE
    demande_for_test.save()
    demande_for_test.refresh_from_db()
    with pytest.raises(TransitionInterdite):
        changer_statut(demande_for_test, Statut.EN_QUALIFICATION, employe_for_test)
    demande_for_test.refresh_from_db()
    assert demande_for_test.statut == Statut.TERMINEE


@pytest.mark.django_db
def test_en_qualification_vers_devis_envoye_fail(demande_for_test, employe_for_test):
    demande_for_test.montant_estime = None
    demande_for_test.statut = Statut.EN_QUALIFICATION
    demande_for_test.save()
    demande_for_test.refresh_from_db()
    with pytest.raises(MontantRequis):
        changer_statut(demande_for_test, Statut.DEVIS_ENVOYE, employe_for_test)
    demande_for_test.refresh_from_db()
    assert demande_for_test.statut == Statut.EN_QUALIFICATION


@pytest.mark.django_db
def test_en_qualification_vers_devis_envoye_success(demande_for_test, employe_for_test):
    demande_for_test.statut = Statut.EN_QUALIFICATION
    demande_for_test.save()
    demande_for_test.refresh_from_db()
    changer_statut(demande_for_test, Statut.DEVIS_ENVOYE, employe_for_test)
    demande_for_test.refresh_from_db()
    assert demande_for_test.statut == Statut.DEVIS_ENVOYE


@pytest.mark.django_db
def test_autre_employe_non_autorise_fail(demande_for_test, autre_employe_for_test):
    with pytest.raises(NonAutorise):
        changer_statut(
            demande_for_test, Statut.EN_QUALIFICATION, autre_employe_for_test
        )
    demande_for_test.refresh_from_db()
    assert demande_for_test.statut == Statut.RECUE


@pytest.mark.django_db
def test_admin_non_assigne_success(demande_for_test, admin_for_test):
    changer_statut(demande_for_test, Statut.EN_QUALIFICATION, admin_for_test)
    demande_for_test.refresh_from_db()
    assert demande_for_test.statut == Statut.EN_QUALIFICATION


@pytest.mark.django_db
def test_autre_employe_transition_interdite_fail(
    demande_for_test, autre_employe_for_test
):
    with pytest.raises(NonAutorise):
        changer_statut(demande_for_test, Statut.TERMINEE, autre_employe_for_test)
    demande_for_test.refresh_from_db()
    assert demande_for_test.statut == Statut.RECUE


@pytest.mark.django_db
def test_reassignation_admin_success(
    demande_for_test, autre_employe_for_test, admin_for_test
):
    changer_assignation(demande_for_test, autre_employe_for_test, admin_for_test)
    demande_for_test.refresh_from_db()
    assert demande_for_test.employe == autre_employe_for_test


@pytest.mark.django_db
def test_reassignation_employe_fail(
    demande_for_test, autre_employe_for_test, employe_for_test
):
    with pytest.raises(NonAutorise):
        changer_assignation(demande_for_test, autre_employe_for_test, employe_for_test)
    demande_for_test.refresh_from_db()
    assert demande_for_test.employe == employe_for_test


@pytest.mark.parametrize("statut", [Statut.TERMINEE, Statut.REFUSEE])
@pytest.mark.django_db
def test_suppression_statut_final_fail(demande_for_test, admin_for_test, statut):
    demande_for_test.statut = statut
    demande_for_test.save()
    pk = demande_for_test.pk
    with pytest.raises(TransitionInterdite):
        supprimer_demande(demande_for_test, admin_for_test)
    assert Demande.objects.filter(pk=pk).exists()


@pytest.mark.django_db
def test_suppression_admin_success(demande_for_test, admin_for_test):
    pk = demande_for_test.pk
    supprimer_demande(demande_for_test, admin_for_test)
    assert not Demande.objects.filter(pk=pk).exists()


@pytest.mark.django_db
def test_suppression_employe_fail(demande_for_test, employe_for_test):
    pk = demande_for_test.pk
    with pytest.raises(NonAutorise):
        supprimer_demande(demande_for_test, employe_for_test)
    assert Demande.objects.filter(pk=pk).exists()


@pytest.mark.django_db
def test_qualification_remplit_montant_du_bareme(demande_for_test, employe_for_test):
    demande_for_test.montant_estime = None
    demande_for_test.save()
    changer_statut(demande_for_test, Statut.EN_QUALIFICATION, employe_for_test)
    demande_for_test.refresh_from_db()
    assert demande_for_test.montant_estime == Decimal("500.00")


@pytest.mark.django_db
def test_qualification_conserve_montant_saisi(demande_for_test, employe_for_test):
    changer_statut(demande_for_test, Statut.EN_QUALIFICATION, employe_for_test)
    demande_for_test.refresh_from_db()
    assert demande_for_test.montant_estime == Decimal("100.00")


@pytest.mark.django_db
def test_qualification_autre_sans_montant(demande_for_test, employe_for_test):
    demande_for_test.montant_estime = None
    demande_for_test.type_renovation = TypeRenovation.AUTRE
    demande_for_test.save()
    changer_statut(demande_for_test, Statut.EN_QUALIFICATION, employe_for_test)
    demande_for_test.refresh_from_db()
    assert demande_for_test.montant_estime is None
