from decimal import Decimal

import pytest
from django.db import IntegrityError

from accounts.models import User
from demandes.models import Client, Demande, TypeRenovation


@pytest.mark.django_db
def test_demande_success():
    employe = User.objects.create_user(
        email="test@test.com", nom="Pierre", password="test123"
    )
    client = Client.objects.create(
        nom="Pierre",
        email="client@test.com",
        adresse_logement="17 rue des marrons - Besancon",
    )

    demande = Demande.objects.create(
        reference="2026-12-0001",
        description="Isolation d'un grenier",
        type_renovation=TypeRenovation.ISOLATION,
        client=client,
        employe=employe,
        montant_estime=Decimal("100.00"),
    )

    assert demande.reference == "2026-12-0001"
    assert demande.description == "Isolation d'un grenier"
    assert demande.type_renovation == TypeRenovation.ISOLATION
    assert demande.client == client
    assert demande.employe == employe
    assert demande.statut == "RECUE"
    assert demande.date_creation is not None
    demande.refresh_from_db()
    assert demande.montant_estime == Decimal("100.00")
    assert client.telephone == ""


@pytest.mark.django_db
def test_create_demande_with_same_reference_fails():
    employe = User.objects.create_user(
        email="test@test.com", nom="Pierre", password="test123"
    )
    client = Client.objects.create(
        nom="Pierre",
        email="client@test.com",
        adresse_logement="17 rue des marrons - Besancon",
    )

    Demande.objects.create(
        reference="2026-12-0001",
        description="Isolation d'un grenier",
        type_renovation=TypeRenovation.ISOLATION,
        client=client,
        employe=employe,
        montant_estime=Decimal("100.00"),
    )
    with pytest.raises(IntegrityError):
        Demande.objects.create(
            reference="2026-12-0001",
            description="Pose VMC",
            type_renovation=TypeRenovation.VENTILATION,
            client=client,
            employe=employe,
            montant_estime=Decimal("200.00"),
        )
