from decimal import Decimal

import pytest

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


@pytest.fixture
def demande_for_test(employe_for_test, client_for_test):
    return Demande.objects.create(
        reference="2026-12-0001",
        description="Isolation d'un grenier",
        type_renovation=TypeRenovation.ISOLATION,
        client=client_for_test,
        employe=employe_for_test,
        montant_estime=Decimal("100.00"),
    )
