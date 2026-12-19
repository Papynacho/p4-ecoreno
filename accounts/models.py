from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager

# Create your models here.
class Role(models.TextChoices):
    EMPLOYE = "EMPLOYE", "Employé"
    ADMIN = "ADMIN", "Administrateur"


class UserManager(BaseUserManager):
    def create_user(self, email, nom, password=None, **extra_fields):
        if not email:
            raise ValueError("The email is required")
        user = self.model(email=self.normalize_email(email), nom=nom, **extra_fields)
        user.set_password(password)  # hashes the password
        user.save(using=self._db)
        return user

    def create_superuser(self, email, nom, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", Role.ADMIN)
        return self.create_user(email, nom, password, **extra_fields)


class User(AbstractUser):
    email = models.EmailField(unique=True)
    nom = models.CharField(max_length=100)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.EMPLOYE)
    first_name = None
    last_name = None
    username = None
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["nom"]
    objects = UserManager()

