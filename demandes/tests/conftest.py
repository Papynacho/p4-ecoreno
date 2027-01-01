import pytest
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient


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
