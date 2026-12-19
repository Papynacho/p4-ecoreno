import pytest
from django.db import IntegrityError

from accounts.models import User


@pytest.mark.django_db
def test_create_user_success():
    user = User.objects.create_user(
        email="test@test.com", nom="Pierre", password="test123"
    )
    assert user.nom == "Pierre"
    assert user.email == "test@test.com"
    assert user.check_password("test123")
    assert user.role == "EMPLOYE"


@pytest.mark.django_db
def test_create_superuser_success():
    user = User.objects.create_superuser(
        email="test@test.com", nom="Pierre", password="test123"
    )
    assert user.nom == "Pierre"
    assert user.email == "test@test.com"
    assert user.check_password("test123")
    assert user.role == "ADMIN"
    assert user.is_staff is True
    assert user.is_superuser is True
    assert user.is_active is True


@pytest.mark.django_db
def test_create_user_no_email_fails():
    with pytest.raises(ValueError, match="email is required"):
        User.objects.create_user(email="", nom="Pierre", password="test123")


@pytest.mark.django_db
def test_create_user_with_2_same_email_fails():
    User.objects.create_user(email="test@test.com", nom="Pierre", password="test123")
    with pytest.raises(IntegrityError):
        User.objects.create_user(
            email="test@test.com", nom="Pierre", password="test123"
        )
