from decimal import Decimal

import pytest
from django.db import IntegrityError

from accounts.models import User
from demandes.models import Client, Demande, TypeRenovation


@pytest.fixture
def employe_for_test():
    return User.objects.create_user(
        email="test@test.com", nom="Pierre", password="test123"
    )


@pytest.fixture
def client_for_test():
    return Client.objects.create(
        nom="Kicasstou",
        email="client@test.com",
        adresse_logement="17 rue des marrons - Besancon",
    )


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
def test_create_demande_with_same_reference_fails(employe_for_test, client_for_test):
    Demande.objects.create(
        reference="2026-12-0001",
        description="Isolation d'un grenier",
        type_renovation=TypeRenovation.ISOLATION,
        client=client_for_test,
        employe=employe_for_test,
        montant_estime=Decimal("100.00"),
    )
    with pytest.raises(IntegrityError):
        Demande.objects.create(
            reference="2026-12-0001",
            description="Pose VMC",
            type_renovation=TypeRenovation.VENTILATION,
            client=client_for_test,
            employe=employe_for_test,
            montant_estime=Decimal("200.00"),
        )
