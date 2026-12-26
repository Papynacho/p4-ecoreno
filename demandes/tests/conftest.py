from decimal import Decimal

import pytest
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from accounts.models import User
from demandes.models import Client, Demande, TypeRenovation


@pytest.fixture
def admin_for_test():
    return User.objects.create_superuser(
        email="admin@test.com", nom="Admin", password="test123"
    )


@pytest.fixture
def employe_for_test():
    return User.objects.create_user(
        email="pierre@test.com", nom="Pierre", password="test123"
    )


@pytest.fixture
def autre_employe_for_test():
    return User.objects.create_user(
        email="jacqueline@test.com", nom="Jacqueline", password="test123"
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


@pytest.fixture
def api_client_for_test():
    return APIClient()


@pytest.fixture
def token_for_test(employe_for_test):
    return Token.objects.create(user=employe_for_test)


@pytest.fixture
def authenticated_api_client_for_test(token_for_test):
    api_client = APIClient()
    api_client.credentials(HTTP_AUTHORIZATION=f"Token {token_for_test.key}")
    return api_client


@pytest.fixture
def admin_token_for_test(admin_for_test):
    return Token.objects.create(user=admin_for_test)


@pytest.fixture
def authenticated_admin_api_client_for_test(admin_token_for_test):
    api_client = APIClient()
    api_client.credentials(HTTP_AUTHORIZATION=f"Token {admin_token_for_test.key}")
    return api_client


@pytest.fixture
def autre_employe_token_for_test(autre_employe_for_test):
    return Token.objects.create(user=autre_employe_for_test)


@pytest.fixture
def authenticated_autre_employe_api_client_for_test(autre_employe_token_for_test):
    api_client = APIClient()
    api_client.credentials(
        HTTP_AUTHORIZATION=f"Token {autre_employe_token_for_test.key}"
    )
    return api_client
