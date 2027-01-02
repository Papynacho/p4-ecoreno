import pytest


@pytest.mark.django_db
def test_list_shows_demandes(client, employe_for_test, demande_for_test):
    client.force_login(employe_for_test)
    reponse = client.get("/demandes")
    assert reponse.status_code == 200
    html = reponse.content.decode()
    assert "2026-12-0001" in html
    assert "Kicasstou" in html
    assert "Reçue" in html


@pytest.mark.django_db
def test_list_filters_by_statut(client, employe_for_test, demande_for_test):
    client.force_login(employe_for_test)
    reponse = client.get("/demandes?statut=TERMINEE")
    html = reponse.content.decode()
    assert "2026-12-0001" not in html
    assert "Aucune demande ne correspond" in html


@pytest.mark.django_db
def test_list_filters_by_type(client, employe_for_test, demande_for_test):
    client.force_login(employe_for_test)
    reponse = client.get("/demandes?type=CHAUFFAGE")
    html = reponse.content.decode()
    assert "2026-12-0001" not in html
    assert "Aucune demande ne correspond" in html


@pytest.mark.django_db
def test_list_keeps_selected_filters(client, employe_for_test):
    client.force_login(employe_for_test)
    reponse = client.get("/demandes?statut=TERMINEE&type=CHAUFFAGE")
    html = reponse.content.decode()
    assert '<option value="TERMINEE" selected>' in html
    assert '<option value="CHAUFFAGE" selected>' in html
