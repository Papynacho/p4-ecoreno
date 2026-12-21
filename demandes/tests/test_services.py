from decimal import Decimal

import pytest
from django.utils import timezone

from demandes.models import Demande, Statut, TypeRenovation
from demandes.services import (
    MontantRequis,
    NonAutorise,
    TransitionInterdite,
    changer_assignation,
    changer_statut,
    creer_demande,
    modifier_demande,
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


@pytest.mark.django_db
def test_creation_controle_attributs(client_for_test, employe_for_test):
    demande = creer_demande(
        client=client_for_test,
        description="Isolation des combles",
        type_renovation=TypeRenovation.ISOLATION,
        utilisateur=employe_for_test,
    )
    demande.refresh_from_db()
    assert demande.statut == Statut.RECUE
    assert demande.montant_estime is None
    assert demande.employe == employe_for_test
    assert demande.client == client_for_test
    assert demande.description == "Isolation des combles"
    assert demande.type_renovation == TypeRenovation.ISOLATION


@pytest.mark.django_db
def test_creation_incremente_reference(client_for_test, employe_for_test):
    prefixe = timezone.now().strftime("%Y-%m")
    premiere = creer_demande(
        client=client_for_test,
        description="Isolation des combles",
        type_renovation=TypeRenovation.ISOLATION,
        utilisateur=employe_for_test,
    )
    deuxieme = creer_demande(
        client=client_for_test,
        description="Isolation des combles",
        type_renovation=TypeRenovation.ISOLATION,
        utilisateur=employe_for_test,
    )
    assert premiere.reference == f"{prefixe}-0001"
    assert deuxieme.reference == f"{prefixe}-0002"


@pytest.mark.django_db
def test_creation_reference_apres_suppression(client_for_test, employe_for_test):
    prefixe = timezone.now().strftime("%Y-%m")
    premiere = creer_demande(
        client=client_for_test,
        description="Isolation des combles",
        type_renovation=TypeRenovation.ISOLATION,
        utilisateur=employe_for_test,
    )
    creer_demande(
        client=client_for_test,
        description="Isolation des combles",
        type_renovation=TypeRenovation.ISOLATION,
        utilisateur=employe_for_test,
    )
    premiere.delete()
    demande = creer_demande(
        client=client_for_test,
        description="Isolation des combles",
        type_renovation=TypeRenovation.ISOLATION,
        utilisateur=employe_for_test,
    )
    assert demande.reference == f"{prefixe}-0003"


@pytest.mark.django_db
def test_modification_un_seul_champ_modifie_employe_assigne(
    demande_for_test, employe_for_test
):
    modifier_demande(
        demande_for_test,
        utilisateur=employe_for_test,
        montant_estime=Decimal("1000.00"),
    )
    demande_for_test.refresh_from_db()
    assert demande_for_test.montant_estime == Decimal("1000.00")
    assert demande_for_test.description == "Isolation d'un grenier"
    assert demande_for_test.type_renovation == TypeRenovation.ISOLATION


@pytest.mark.django_db
def test_modification_un_seul_champ_modifie_admin(demande_for_test, admin_for_test):
    modifier_demande(
        demande_for_test,
        utilisateur=admin_for_test,
        montant_estime=Decimal("1000.00"),
    )
    demande_for_test.refresh_from_db()
    assert demande_for_test.montant_estime == Decimal("1000.00")
    assert demande_for_test.description == "Isolation d'un grenier"
    assert demande_for_test.type_renovation == TypeRenovation.ISOLATION


@pytest.mark.django_db
def test_modification_un_seul_champ_modifie_autre_employe(
    demande_for_test, autre_employe_for_test
):
    with pytest.raises(NonAutorise):
        modifier_demande(
            demande_for_test,
            utilisateur=autre_employe_for_test,
            montant_estime=Decimal("1000.00"),
        )
    demande_for_test.refresh_from_db()
    assert demande_for_test.montant_estime == Decimal("100.00")
    assert demande_for_test.description == "Isolation d'un grenier"
    assert demande_for_test.type_renovation == TypeRenovation.ISOLATION


@pytest.mark.parametrize("statut", [Statut.PLANIFIEE, Statut.TERMINEE, Statut.REFUSEE])
@pytest.mark.django_db
def test_modification_statut_non_modifiable(demande_for_test, employe_for_test, statut):
    demande_for_test.statut = statut
    demande_for_test.save()
    with pytest.raises(TransitionInterdite):
        modifier_demande(
            demande_for_test,
            utilisateur=employe_for_test,
            montant_estime=Decimal("1000.00"),
        )
    demande_for_test.refresh_from_db()
    assert demande_for_test.statut == statut
    assert demande_for_test.montant_estime == Decimal("100.00")


@pytest.mark.django_db
def test_modification_statut_devis_envoye_success(demande_for_test, employe_for_test):
    demande_for_test.statut = Statut.DEVIS_ENVOYE
    demande_for_test.save()
    modifier_demande(
        demande_for_test,
        utilisateur=employe_for_test,
        montant_estime=Decimal("600.00"),
    )
    demande_for_test.refresh_from_db()
    assert demande_for_test.statut == Statut.DEVIS_ENVOYE
    assert demande_for_test.montant_estime == Decimal("600.00")


@pytest.mark.django_db
def test_modification_champ_non_modifiable_fail(demande_for_test, employe_for_test):
    with pytest.raises(ValueError):
        modifier_demande(
            demande_for_test,
            utilisateur=employe_for_test,
            reference="2026-12-256977",
        )
        demande_for_test.refresh_from_db()
        assert demande_for_test.reference == "2026-12-0001"


@pytest.mark.django_db
def test_modification_effacement_en_devis_envoye_fail(
    demande_for_test, employe_for_test
):
    demande_for_test.statut = Statut.DEVIS_ENVOYE
    demande_for_test.save()
    with pytest.raises(MontantRequis):
        modifier_demande(
            demande_for_test,
            utilisateur=employe_for_test,
            montant_estime=None,
        )
        demande_for_test.refresh_from_db()
        assert demande_for_test.montant_estime == Decimal("100.00")


@pytest.mark.django_db
def test_modification_description_seule_en_devis_envoye_success(
    demande_for_test, employe_for_test
):
    demande_for_test.statut = Statut.DEVIS_ENVOYE
    demande_for_test.save()
    modifier_demande(
        demande_for_test,
        utilisateur=employe_for_test,
        description="Isolation des combles",
    )
    demande_for_test.refresh_from_db()
    assert demande_for_test.description == "Isolation des combles"
    assert demande_for_test.montant_estime == Decimal("100.00")
    assert demande_for_test.statut == Statut.DEVIS_ENVOYE
