import pytest


@pytest.mark.django_db
def test_list_without_authentication_returns_401(api_client_for_test):
    response = api_client_for_test.get("/api/demandes")
    assert response.status_code == 401


@pytest.mark.django_db
def test_list_with_valid_token_returns_200(authenticated_api_client_for_test):
    response = authenticated_api_client_for_test.get("/api/demandes")
    assert response.status_code == 200
