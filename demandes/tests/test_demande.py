from decimal import Decimal

import pytest
from django.db import IntegrityError
from django.db.models import ProtectedError

from demandes.models import Demande, TypeRenovation


@pytest.mark.django_db
def test_demande_success(employe_for_test, client_for_test):
    demande = Demande.objects.create(
        reference="2026-12-0001",
        description="Isolation d'un grenier",
        type_renovation=TypeRenovation.ISOLATION,
        client=client_for_test,
        employe=employe_for_test,
        montant_estime=Decimal("100.00"),
    )
    assert demande.reference == "2026-12-0001"
    assert demande.description == "Isolation d'un grenier"
    assert demande.type_renovation == TypeRenovation.ISOLATION
    assert demande.client == client_for_test
    assert demande.employe == employe_for_test
    assert demande.statut == "RECUE"
    assert demande.date_creation is not None
    demande.refresh_from_db()
    assert demande.montant_estime == Decimal("100.00")
    assert client_for_test.telephone == ""


@pytest.mark.django_db
def test_create_demande_with_same_reference_fails(
    employe_for_test, client_for_test, demande_for_test
):
    with pytest.raises(IntegrityError):
        Demande.objects.create(
            reference=demande_for_test,
            description="Pose VMC",
            type_renovation=TypeRenovation.VENTILATION,
            client=client_for_test,
            employe=employe_for_test,
            montant_estime=Decimal("200.00"),
        )


@pytest.mark.django_db
def test_delete_client_with_demande_fail(
    employe_for_test, client_for_test, demande_for_test
):
    with pytest.raises(ProtectedError):
        client_for_test.delete()


@pytest.mark.django_db
def test_delete_employe_with_demande_fail(
    employe_for_test, client_for_test, demande_for_test
):
    with pytest.raises(ProtectedError):
        employe_for_test.delete()
