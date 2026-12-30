from decimal import Decimal

import pytest
from rest_framework.authtoken.models import Token

from demandes.models import Client, Demande, Statut, TypeRenovation
from demandes.services import creer_demande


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


@pytest.mark.django_db
def test_n_plus_1(
    authenticated_api_client_for_test,
    client_for_test,
    employe_for_test,
    django_assert_num_queries,
):
    creer_demande(client_for_test, "First", TypeRenovation.ISOLATION, employe_for_test)
    creer_demande(
        client_for_test, "Second", TypeRenovation.VENTILATION, employe_for_test
    )
    with django_assert_num_queries(2):
        response = authenticated_api_client_for_test.get("/api/demandes")
    assert response.status_code == 200
    assert len(response.json()) == 2


@pytest.mark.django_db
def test_list_filters_by_statut(
    authenticated_api_client_for_test,
    client_for_test,
    employe_for_test,
):
    first = creer_demande(
        client_for_test, "First", TypeRenovation.ISOLATION, employe_for_test
    )
    first.statut = Statut.EN_QUALIFICATION
    first.save()
    creer_demande(
        client_for_test, "Second", TypeRenovation.VENTILATION, employe_for_test
    )

    response = authenticated_api_client_for_test.get(
        "/api/demandes?statut=EN_QUALIFICATION"
    )
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 1
    assert content[0]["description"] == "First"


@pytest.mark.django_db
def test_list_filters_by_type(
    authenticated_api_client_for_test,
    client_for_test,
    employe_for_test,
):
    creer_demande(client_for_test, "First", TypeRenovation.ISOLATION, employe_for_test)
    creer_demande(
        client_for_test, "Second", TypeRenovation.VENTILATION, employe_for_test
    )
    response = authenticated_api_client_for_test.get("/api/demandes?type=ISOLATION")
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 1
    assert content[0]["type"] == "ISOLATION"


@pytest.mark.django_db
def test_list_filters_by_statut_and_type(
    authenticated_api_client_for_test,
    client_for_test,
    employe_for_test,
):
    first = creer_demande(
        client_for_test, "First", TypeRenovation.ISOLATION, employe_for_test
    )
    first.statut = Statut.EN_QUALIFICATION
    first.save()
    second = creer_demande(
        client_for_test, "Second", TypeRenovation.VENTILATION, employe_for_test
    )
    second.statut = Statut.EN_QUALIFICATION
    second.save()
    creer_demande(
        client_for_test, "Third", TypeRenovation.VENTILATION, employe_for_test
    )
    response = authenticated_api_client_for_test.get(
        "/api/demandes?statut=EN_QUALIFICATION&type=VENTILATION"
    )
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 1
    assert content[0]["type"] == "VENTILATION"
    assert content[0]["description"] == "Second"


@pytest.mark.django_db
@pytest.mark.parametrize("query", ["statut=INCONNU", "type=INCONNU"])
def test_list_with_unknown_filter_value_returns_400(
    authenticated_api_client_for_test, query
):
    response = authenticated_api_client_for_test.get(f"/api/demandes?{query}")
    assert response.status_code == 400


@pytest.mark.django_db
def test_list_with_valid_statut_without_match_returns_empty_list(
    authenticated_api_client_for_test,
    client_for_test,
    employe_for_test,
):
    creer_demande(client_for_test, "First", TypeRenovation.ISOLATION, employe_for_test)
    response = authenticated_api_client_for_test.get("/api/demandes?statut=TERMINEE")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.django_db
def test_get_id_success(authenticated_api_client_for_test, demande_for_test):
    response = authenticated_api_client_for_test.get(
        f"/api/demandes/{demande_for_test.pk}"
    )
    assert response.status_code == 200
    content = response.json()
    assert content["id"] == demande_for_test.pk
    assert content["reference"] == "2026-12-0001"
    assert content["description"] == "Isolation d'un grenier"
    assert content["client"]["nom"] == "Kicasstou"


@pytest.mark.django_db
def test_get_unknown_id_returns_404(
    authenticated_api_client_for_test, demande_for_test
):
    response = authenticated_api_client_for_test.get("/api/demandes/99999")
    assert response.status_code == 404


@pytest.mark.django_db
def test_post_demande_success(authenticated_api_client_for_test, client_for_test):
    response = authenticated_api_client_for_test.post(
        "/api/demandes",
        {
            "clientId": client_for_test.pk,
            "description": "Isolation de la toiture",
            "type": "ISOLATION",
        },
        format="json",
    )
    assert response.status_code == 201
    content = response.json()
    assert content["description"] == "Isolation de la toiture"
    assert content["client"]["nom"] == "Kicasstou"
    assert content["type"] == "ISOLATION"
    assert content["statut"] == "RECUE"
    assert content["employe"]["nom"] == "Pierre"
    assert response["Location"] == f"/api/demandes/{content['id']}"


@pytest.mark.django_db
@pytest.mark.parametrize(
    "field, value",
    [
        ("clientId", 999999),
        ("description", ""),
        ("type", "INCONNU"),
    ],
)
def test_post_demande_with_invalid_field_returns_400(
    authenticated_api_client_for_test, client_for_test, field, value
):
    body = {
        "clientId": client_for_test.pk,
        "description": "Isolation de la toiture",
        "type": "ISOLATION",
    }
    body[field] = value
    response = authenticated_api_client_for_test.post(
        "/api/demandes", body, format="json"
    )
    assert response.status_code == 400
    assert Demande.objects.count() == 0


@pytest.mark.django_db
@pytest.mark.parametrize("field", ["clientId", "description", "type"])
def test_post_demande_with_missing_field_returns_400(
    authenticated_api_client_for_test, client_for_test, field
):
    body = {
        "clientId": client_for_test.pk,
        "description": "Isolation de la toiture",
        "type": "ISOLATION",
    }
    del body[field]
    response = authenticated_api_client_for_test.post(
        "/api/demandes", body, format="json"
    )
    assert response.status_code == 400
    assert Demande.objects.count() == 0


@pytest.mark.django_db
def test_post_demande_assigns_authenticated_user_success(
    authenticated_admin_api_client_for_test,
    client_for_test,
    employe_for_test,
):
    body = {
        "clientId": client_for_test.pk,
        "description": "Isolation de la toiture",
        "type": "ISOLATION",
    }
    response = authenticated_admin_api_client_for_test.post(
        "/api/demandes", body, format="json"
    )
    assert response.status_code == 201
    content = response.json()
    assert content["employe"]["nom"] == "Admin"


@pytest.mark.django_db
def test_post_without_authentication_returns_401(
    api_client_for_test,
    client_for_test,
    employe_for_test,
):
    body = {
        "clientId": client_for_test.pk,
        "description": "Isolation de la toiture",
        "type": "ISOLATION",
    }
    response = api_client_for_test.post("/api/demandes", body, format="json")
    assert response.status_code == 401
    assert Demande.objects.count() == 0


@pytest.mark.django_db
def test_put_demande_description_success(
    authenticated_api_client_for_test, demande_for_test
):
    body = {
        "description": "Modification de la terrasse",
    }
    response = authenticated_api_client_for_test.put(
        f"/api/demandes/{demande_for_test.pk}", body, format="json"
    )
    demande_for_test.refresh_from_db()
    assert response.status_code == 200
    content = response.json()
    assert content["description"] == "Modification de la terrasse"
    assert content["reference"] == "2026-12-0001"
    assert content["statut"] == "RECUE"
    assert demande_for_test.description == "Modification de la terrasse"


@pytest.mark.django_db
def test_put_demande_status_success(
    authenticated_api_client_for_test, demande_for_test
):
    body = {
        "statut": "EN_QUALIFICATION",
    }
    response = authenticated_api_client_for_test.put(
        f"/api/demandes/{demande_for_test.pk}", body, format="json"
    )
    demande_for_test.refresh_from_db()
    assert response.status_code == 200
    content = response.json()
    assert content["reference"] == "2026-12-0001"
    assert content["statut"] == "EN_QUALIFICATION"
    assert demande_for_test.statut == "EN_QUALIFICATION"
    assert demande_for_test.employe.nom == "Pierre"


@pytest.mark.django_db
def test_put_demande_amount_success(
    authenticated_api_client_for_test, demande_for_test
):
    body = {
        "montantEstime": "250.00",
    }
    response = authenticated_api_client_for_test.put(
        f"/api/demandes/{demande_for_test.pk}", body, format="json"
    )
    demande_for_test.refresh_from_db()
    assert response.status_code == 200
    content = response.json()
    assert content["montantEstime"] == "250.00"
    assert demande_for_test.montant_estime == Decimal("250.00")


@pytest.mark.django_db
def test_put_demande_type_success(
    authenticated_api_client_for_test,
    demande_for_test,
):
    body = {
        "type": "CHAUFFAGE",
    }
    response = authenticated_api_client_for_test.put(
        f"/api/demandes/{demande_for_test.pk}", body, format="json"
    )
    demande_for_test.refresh_from_db()
    assert response.status_code == 200
    content = response.json()
    assert content["type"] == "CHAUFFAGE"
    assert demande_for_test.type_renovation == "CHAUFFAGE"


@pytest.mark.django_db
def test_put_demande_amount_and_status_success(
    authenticated_api_client_for_test, demande_for_test
):
    demande_for_test.statut = Statut.EN_QUALIFICATION
    demande_for_test.montant_estime = None
    demande_for_test.save()
    body = {
        "statut": "DEVIS_ENVOYE",
        "montantEstime": "500.00",
    }
    response = authenticated_api_client_for_test.put(
        f"/api/demandes/{demande_for_test.pk}", body, format="json"
    )
    demande_for_test.refresh_from_db()
    assert response.status_code == 200
    content = response.json()
    assert content["statut"] == "DEVIS_ENVOYE"
    assert content["montantEstime"] == "500.00"
    assert demande_for_test.montant_estime == Decimal("500.00")


@pytest.mark.django_db
def test_put_demande_with_empty_body_returns_400(
    authenticated_api_client_for_test, demande_for_test
):
    body = {}
    response = authenticated_api_client_for_test.put(
        f"/api/demandes/{demande_for_test.pk}", body, format="json"
    )
    demande_for_test.refresh_from_db()
    assert response.status_code == 400
    assert demande_for_test.statut == "RECUE"
    assert demande_for_test.montant_estime == Decimal("100.00")
    assert demande_for_test.description == "Isolation d'un grenier"


@pytest.mark.django_db
def test_put_demande_forbidden_transition_returns_409(
    authenticated_api_client_for_test, demande_for_test
):
    body = {"statut": "TERMINEE"}
    response = authenticated_api_client_for_test.put(
        f"/api/demandes/{demande_for_test.pk}", body, format="json"
    )
    demande_for_test.refresh_from_db()
    assert response.status_code == 409
    content = response.json()
    assert demande_for_test.statut == "RECUE"
    assert content["code"] == "TRANSITION_INTERDITE"
    assert content["message"]


@pytest.mark.django_db
def test_put_demande_forbidden_non_authorized_user_returns_403(
    demande_for_test, authenticated_autre_employe_api_client_for_test
):
    body = {"statut": "EN_QUALIFICATION"}
    response = authenticated_autre_employe_api_client_for_test.put(
        f"/api/demandes/{demande_for_test.pk}", body, format="json"
    )
    demande_for_test.refresh_from_db()
    assert response.status_code == 403
    content = response.json()
    assert demande_for_test.statut == "RECUE"
    assert content["code"] == "NON_AUTORISE"
    assert content["message"]


@pytest.mark.django_db
def test_put_demande_failed_status_change_rolls_back_modification_returns_400(
    authenticated_api_client_for_test, demande_for_test
):
    demande_for_test.statut = Statut.EN_QUALIFICATION
    demande_for_test.save()
    body = {
        "statut": "DEVIS_ENVOYE",
        "montantEstime": None,
    }
    response = authenticated_api_client_for_test.put(
        f"/api/demandes/{demande_for_test.pk}", body, format="json"
    )
    demande_for_test.refresh_from_db()
    content = response.json()
    assert response.status_code == 400
    assert content["code"] == "MONTANT_REQUIS"
    assert content["message"]
    assert demande_for_test.statut == "EN_QUALIFICATION"
    assert demande_for_test.montant_estime == Decimal("100.00")


@pytest.mark.django_db
def test_put_without_authentication_returns_401(api_client_for_test, demande_for_test):
    body = {
        "description": "Nouvelle description",
    }
    response = api_client_for_test.put(
        f"/api/demandes/{demande_for_test.pk}", body, format="json"
    )
    assert response.status_code == 401
    demande_for_test.refresh_from_db()
    assert demande_for_test.description == "Isolation d'un grenier"


@pytest.mark.django_db
def test_put_demande_with_unknown_field_returns_400(
    authenticated_api_client_for_test, demande_for_test
):
    body = {
        "description": "Nouvelle description",
        "montantEstim": "300",
    }
    response = authenticated_api_client_for_test.put(
        f"/api/demandes/{demande_for_test.pk}", body, format="json"
    )
    assert response.status_code == 400
    assert "montantEstim" in str(response.json())
    demande_for_test.refresh_from_db()
    assert demande_for_test.montant_estime == Decimal("100.00")
    assert demande_for_test.description == "Isolation d'un grenier"


@pytest.mark.django_db
def test_put_assignation_success(
    authenticated_admin_api_client_for_test, demande_for_test, autre_employe_for_test
):
    body = {
        "employeId": autre_employe_for_test.pk,
    }
    response = authenticated_admin_api_client_for_test.put(
        f"/api/demandes/{demande_for_test.pk}/assignation", body, format="json"
    )
    assert response.status_code == 200
    demande_for_test.refresh_from_db()
    content = response.json()
    assert content["employe"]["id"] == autre_employe_for_test.pk
    assert content["employe"]["nom"] == "Jacqueline"
    assert demande_for_test.employe == autre_employe_for_test


@pytest.mark.django_db
def test_put_assignation_by_employee_returns_403(
    authenticated_api_client_for_test,
    demande_for_test,
    autre_employe_for_test,
):
    body = {
        "employeId": autre_employe_for_test.pk,
    }
    response = authenticated_api_client_for_test.put(
        f"/api/demandes/{demande_for_test.pk}/assignation", body, format="json"
    )
    assert response.status_code == 403
    content = response.json()
    assert content["code"] == "NON_AUTORISE"
    assert content["message"]
    demande_for_test.refresh_from_db()
    assert demande_for_test.employe.nom == "Pierre"


@pytest.mark.django_db
def test_put_assignation_unknown_demande_returns_404(
    authenticated_admin_api_client_for_test,
    demande_for_test,
    autre_employe_for_test,
):

    body = {
        "employeId": autre_employe_for_test.pk,
    }
    response = authenticated_admin_api_client_for_test.put(
        "/api/demandes/99999/assignation", body, format="json"
    )
    assert response.status_code == 404
    demande_for_test.refresh_from_db()
    assert demande_for_test.employe.nom == "Pierre"


@pytest.mark.django_db
def test_put_assignation_unknown_employe_returns_400(
    authenticated_admin_api_client_for_test,
    demande_for_test,
):
    body = {
        "employeId": 9999999,
    }
    response = authenticated_admin_api_client_for_test.put(
        f"/api/demandes/{demande_for_test.pk}/assignation", body, format="json"
    )
    assert response.status_code == 400
    content = response.json()
    assert "employeId" in content
    demande_for_test.refresh_from_db()
    assert demande_for_test.employe.nom == "Pierre"
    assert "does not exist" in str(content)


@pytest.mark.django_db
def test_supprimer_demande_admin_success(
    authenticated_admin_api_client_for_test,
    demande_for_test,
):
    pk = demande_for_test.pk
    response = authenticated_admin_api_client_for_test.delete(f"/api/demandes/{pk}")
    assert response.status_code == 200
    content = response.json()
    assert content["code"] == "DEMANDE_SUPPRIMEE"
    assert content["message"]
    assert not Demande.objects.filter(pk=pk).exists()


@pytest.mark.django_db
def test_supprimer_demande_employe_returns_403(
    authenticated_api_client_for_test,
    demande_for_test,
):
    pk = demande_for_test.pk
    response = authenticated_api_client_for_test.delete(f"/api/demandes/{pk}")
    assert response.status_code == 403
    content = response.json()
    assert content["code"] == "NON_AUTORISE"
    assert content["message"]
    assert Demande.objects.filter(pk=pk).exists()


@pytest.mark.django_db
def test_supprimer_demande_unknown_returns_404(
    authenticated_admin_api_client_for_test,
    demande_for_test,
):
    response = authenticated_admin_api_client_for_test.delete(
        "/api/demandes/99999",
    )
    assert response.status_code == 404
    content = response.json()
    assert "detail" in content
    assert Demande.objects.filter(pk=demande_for_test.pk).exists()


@pytest.mark.django_db
def test_supprimer_demande_final_status_returns_409(
    authenticated_admin_api_client_for_test,
    demande_for_test,
):
    demande_for_test.statut = Statut.TERMINEE
    demande_for_test.save()
    response = authenticated_admin_api_client_for_test.delete(
        f"/api/demandes/{demande_for_test.pk}"
    )
    assert response.status_code == 409
    content = response.json()
    assert content["code"] == "TRANSITION_INTERDITE"
    assert content["message"]
    assert Demande.objects.filter(pk=demande_for_test.pk).exists()


@pytest.mark.django_db
def test_supprimer_demande_unauthenticated_returns_401(
    api_client_for_test,
    demande_for_test,
):
    response = api_client_for_test.delete(f"/api/demandes/{demande_for_test.pk}")
    assert response.status_code == 401
    content = response.json()
    assert "detail" in content
    assert Demande.objects.filter(pk=demande_for_test.pk).exists()


@pytest.mark.django_db
def test_get_employes_admin_success(
    authenticated_admin_api_client_for_test,
    employe_for_test,
    autre_employe_for_test,
):
    response = authenticated_admin_api_client_for_test.get("/api/employes")
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 3
    assert {e["nom"] for e in content} == {"Pierre", "Jacqueline", "Admin"}
    assert set(content[0]) == {"id", "nom", "email", "role"}


@pytest.mark.django_db
def test_get_employes_employee_returns_403(
    authenticated_api_client_for_test,
):
    response = authenticated_api_client_for_test.get("/api/employes")
    assert response.status_code == 403
    content = response.json()
    assert content["code"] == "NON_AUTORISE"
    assert content["message"]


@pytest.mark.django_db
def test_get_employes_unauthenticated_returns_401(api_client_for_test):
    response = api_client_for_test.get("/api/employes")
    assert response.status_code == 401
    content = response.json()
    assert "detail" in content


@pytest.mark.django_db
def test_auth_login_success(api_client_for_test, employe_for_test):
    body = {"email": employe_for_test.email, "motDePasse": "test123"}
    response = api_client_for_test.post("/api/auth/login", body, format="json")
    assert response.status_code == 200
    content = response.json()
    assert set(content) == {"token"}
    api_client_for_test.credentials(HTTP_AUTHORIZATION=f"Token {content['token']}")
    response = api_client_for_test.get("/api/demandes")
    assert response.status_code == 200


@pytest.mark.django_db
def test_auth_login_unknown_email(api_client_for_test, employe_for_test):
    body = {"email": "invalid@test.com", "motDePasse": "test789"}
    response = api_client_for_test.post("/api/auth/login", body, format="json")
    assert response.status_code == 401
    content = response.json()
    assert content["code"] == "IDENTIFIANTS_INVALIDES"
    assert content["message"]
    assert Token.objects.count() == 0


@pytest.mark.django_db
def test_auth_login_wrong_password(api_client_for_test, employe_for_test):
    body = {"email": employe_for_test.email, "motDePasse": "test789"}
    response = api_client_for_test.post("/api/auth/login", body, format="json")
    assert response.status_code == 401
    content = response.json()
    assert content["code"] == "IDENTIFIANTS_INVALIDES"
    assert content["message"]
    assert Token.objects.count() == 0


@pytest.mark.django_db
@pytest.mark.parametrize(
    "body, field",
    [
        ({"motDePasse": "test123"}, "email"),
        ({"email": "pierre@test.com"}, "motDePasse"),
        ({"email": "pas-un-email", "motDePasse": "test123"}, "email"),
    ],
)
def test_auth_login_invalid_body_returns_400(
    api_client_for_test, employe_for_test, body, field
):
    response = api_client_for_test.post("/api/auth/login", body, format="json")
    assert response.status_code == 400
    content = response.json()
    assert field in content
    assert Token.objects.count() == 0


@pytest.mark.django_db
def test_get_clients_success(authenticated_api_client_for_test, client_for_test):
    Client.objects.create(
        nom="Adeline",
        email="adeline@test.com",
        telephone="0637528545",
        adresse_logement="1 rue Maupassant - 25 Dôle",
    )

    response = authenticated_api_client_for_test.get("/api/clients")
    assert response.status_code == 200
    content = response.json()
    assert len(content) == 2
    assert [c["nom"] for c in content] == ["Adeline", "Kicasstou"]
    assert content[1] == {
        "id": client_for_test.pk,
        "nom": "Kicasstou",
        "email": "client@test.com",
        "telephone": "",
        "adresseLogement": "17 rue des marrons - Besancon",
    }


@pytest.mark.django_db
def test_get_clients_unauthenticated_returns_401(api_client_for_test):
    response = api_client_for_test.get("/api/clients")
    assert response.status_code == 401
    content = response.json()
    assert "detail" in content


@pytest.mark.django_db
def test_post_client_success(authenticated_api_client_for_test):
    body = {
        "nom": "Testclient",
        "email": "testclient@test.com",
        "telephone": "0637528545",
        "adresseLogement": "17 rue Mozart - Dijon",
    }
    response = authenticated_api_client_for_test.post(
        "/api/clients", body, format="json"
    )
    assert response.status_code == 201
    content = response.json()
    client = Client.objects.get(pk=content["id"])
    assert client.nom == "Testclient"
    assert client.email == "testclient@test.com"
    assert client.telephone == "0637528545"
    assert client.adresse_logement == "17 rue Mozart - Dijon"
    assert content == {
        "id": client.pk,
        "nom": "Testclient",
        "email": "testclient@test.com",
        "telephone": "0637528545",
        "adresseLogement": "17 rue Mozart - Dijon",
    }


@pytest.mark.django_db
@pytest.mark.parametrize(
    "body, field",
    [
        (
            {
                "nom": "",
                "email": "testclient@test.com",
                "adresseLogement": "17 rue Mozart - Dijon",
                "telephone": "",
            },
            "nom",
        ),
        (
            {
                "nom": "Testclient",
                "email": "pas_un_email",
                "adresseLogement": "17 rue Mozart - Dijon",
                "telephone": "",
            },
            "email",
        ),
        (
            {
                "nom": "Testclient",
                "email": "testclient@test.com",
                "adresseLogement": "",
                "telephone": "",
            },
            "adresseLogement",
        ),
    ],
)
def test_post_client_invalid_body_returns_400(
    authenticated_api_client_for_test, body, field
):

    response = authenticated_api_client_for_test.post(
        "/api/clients", body, format="json"
    )
    assert response.status_code == 400
    assert Client.objects.count() == 0
    content = response.json()
    assert field in content


@pytest.mark.django_db
def test_post_client_telephone_optional(authenticated_api_client_for_test):
    body = {
        "nom": "Testclient",
        "email": "testclient@test.com",
        "adresseLogement": "17 rue Mozart - Dijon",
    }
    response = authenticated_api_client_for_test.post(
        "/api/clients", body, format="json"
    )
    assert response.status_code == 201
    content = response.json()
    client = Client.objects.get(pk=content["id"])
    assert client.telephone == ""


@pytest.mark.django_db
def test_post_client_unauthenticated_returns_401(api_client_for_test):
    body = {
        "nom": "Testclient",
        "email": "testclient@test.com",
        "telephone": "0637528545",
        "adresseLogement": "17 rue Mozart - Dijon",
    }
    response = api_client_for_test.post("/api/clients", body, format="json")
    assert response.status_code == 401
    assert Client.objects.count() == 0
    content = response.json()
    assert "detail" in content


@pytest.mark.django_db
def test_get_schema_without_token_returns_200(api_client_for_test):
    response = api_client_for_test.get("/api/schema", {"format": "json"})
    assert response.status_code == 200
    content = response.json()
    assert content["info"]["title"] == "EcoRéno API"
    assert "/api/demandes" in content["paths"]
    assert "/api/clients" in content["paths"]
    assert "/api/employes" in content["paths"]


@pytest.mark.django_db
def test_get_docs_without_token_returns_200(api_client_for_test):
    response = api_client_for_test.get("/api/docs")
    assert response.status_code == 200
    html = response.content.decode()
    assert "EcoRéno API" in html


@pytest.mark.django_db
def test_schema_documents_login(api_client_for_test):
    response = api_client_for_test.get("/api/schema", {"format": "json"})
    assert response.status_code == 200
    content = response.json()
    login = content["paths"]["/api/auth/login"]["post"]
    assert set(login["responses"]) == {"200", "400", "401"}


@pytest.mark.django_db
def test_schema_documents_employes(api_client_for_test):
    response = api_client_for_test.get("/api/schema", {"format": "json"})
    assert response.status_code == 200
    content = response.json()
    operation = content["paths"]["/api/employes"]["get"]
    assert set(operation["responses"]) == {"200", "401", "403"}
    assert "content" in operation["responses"]["200"]


@pytest.mark.django_db
def test_schema_documents_create_demande(api_client_for_test):
    response = api_client_for_test.get("/api/schema", {"format": "json"})
    assert response.status_code == 200
    content = response.json()
    operation = content["paths"]["/api/demandes"]["post"]
    body = operation["requestBody"]["content"]["application/json"]["schema"]
    assert body["$ref"] == "#/components/schemas/DemandeCreate"
    assert set(operation["responses"]) == {"201", "400", "401"}


@pytest.mark.django_db
@pytest.mark.parametrize(
    "path, method, schema",
    [
        ("/api/demandes/{id}", "put", "DemandeUpdate"),
        ("/api/demandes/{id}/assignation", "put", "Assignation"),
    ],
)
def test_schema_documents_demande_request_bodies(
    api_client_for_test, path, method, schema
):
    response = api_client_for_test.get("/api/schema", {"format": "json"})
    assert response.status_code == 200
    operation = response.json()["paths"][path][method]
    body = operation["requestBody"]["content"]["application/json"]["schema"]
    assert body["$ref"] == f"#/components/schemas/{schema}"


@pytest.mark.django_db
@pytest.mark.parametrize(
    "method, path",
    [("GET", "/api/demandes/1"), ("PUT", "/api/demandes/1/assignation")],
)
def test_demande_routes_without_token_return_401(api_client_for_test, method, path):
    response = api_client_for_test.generic(method, path)
    assert response.status_code == 401


@pytest.mark.django_db
@pytest.mark.parametrize(
    "method, path, codes",
    [
        ("post", "/api/auth/login", {"200", "400", "401"}),
        ("get", "/api/clients", {"200", "401"}),
        ("post", "/api/clients", {"201", "400", "401"}),
        ("get", "/api/demandes", {"200", "400", "401"}),
        ("post", "/api/demandes", {"201", "400", "401"}),
        ("get", "/api/demandes/{id}", {"200", "401", "404"}),
        ("put", "/api/demandes/{id}", {"200", "400", "401", "403", "404", "409"}),
        ("delete", "/api/demandes/{id}", {"200", "401", "403", "404", "409"}),
        ("put", "/api/demandes/{id}/assignation", {"200", "400", "401", "403", "404"}),
        ("get", "/api/employes", {"200", "401", "403"}),
    ],
)
def test_schema_documents_response_codes(api_client_for_test, method, path, codes):
    response = api_client_for_test.get("/api/schema", {"format": "json"})
    assert response.status_code == 200
    operation = response.json()["paths"][path][method]
    assert set(operation["responses"]) == codes
