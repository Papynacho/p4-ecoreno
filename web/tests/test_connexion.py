import pytest


@pytest.mark.django_db
def test_login_with_valid_credentials_redirects_to_list(client, employe_for_test):
    reponse = client.post(
        "/connexion", {"email": "pierre@test.com", "mot_de_passe": "test123"}
    )

    assert reponse.status_code == 302
    assert reponse.url == "/demandes"
    assert "_auth_user_id" in client.session


@pytest.mark.django_db
def test_login_with_wrong_password_shows_error(client, employe_for_test):
    reponse = client.post(
        "/connexion", {"email": "pierre@test.com", "mot_de_passe": "test12"}
    )
    assert reponse.status_code == 200
    html = reponse.content.decode("utf-8")
    assert "Email ou mot de passe incorrect" in html
    assert "_auth_user_id" not in client.session


def test_list_requires_login(client):
    reponse = client.get("/demandes")
    assert reponse.status_code == 302
    assert reponse.url == "/connexion?next=/demandes"
