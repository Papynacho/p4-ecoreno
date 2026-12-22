import pytest


@pytest.mark.django_db
def test_list_without_authentication_returns_401(api_client_for_test):
    response = api_client_for_test.get("/api/demandes")
    assert response.status_code == 401
