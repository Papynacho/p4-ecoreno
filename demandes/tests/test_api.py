import pytest


@pytest.mark.django_db
def test_list_without_authentication_returns_401(api_client_for_test):
    response = api_client_for_test.get("/api/demandes")
    assert response.status_code == 401


@pytest.mark.django_db
def test_list_with_valid_token_returns_200(authenticated_api_client_for_test):
    response = authenticated_api_client_for_test.get("/api/demandes")
    assert response.status_code == 200


@pytest.mark.django_db
def test_list_returns_demande_json_content(
    authenticated_api_client_for_test,
    demande_for_test,
    client_for_test,
    employe_for_test,
):
    response = authenticated_api_client_for_test.get("/api/demandes")
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 1
    item = content[0]
    assert set(item) == {
        "id",
        "reference",
        "description",
        "type",
        "statut",
        "montantEstime",
        "dateCreation",
        "dateMaj",
        "client",
        "employe",
    }
    assert item["id"] == demande_for_test.pk
    assert item["reference"] == "2026-12-0001"
    assert item["description"] == "Isolation d'un grenier"
    assert item["type"] == "ISOLATION"
    assert item["statut"] == "RECUE"
    assert item["montantEstime"] == "100.00"
    assert item["client"] == {"id": client_for_test.pk, "nom": "Kicasstou"}
    assert item["employe"] == {"id": employe_for_test.pk, "nom": "Pierre"}
    assert item["dateCreation"] is not None
    assert item["dateMaj"] is not None
