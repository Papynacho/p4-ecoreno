from django.conf import settings
from django.db import models


class Client(models.Model):
    nom = models.CharField(max_length=100)
    email = models.EmailField(max_length=100)
    telephone = models.CharField(max_length=20, blank=True)
    adresse_logement = models.CharField(max_length=100)

    def __str__(self):
        return self.nom


class TypeRenovation(models.TextChoices):
    ISOLATION = "ISOLATION", "Isolation"
    CHAUFFAGE = "CHAUFFAGE", "Chauffage"
    VENTILATION = "VENTILATION", "Ventilation"
    MENUISERIES = "MENUISERIES", "Menuiseries"
    AUTRE = "AUTRE", "Autre"


class Statut(models.TextChoices):
    RECUE = "RECUE", "Reçue"
    EN_QUALIFICATION = "EN_QUALIFICATION", "En qualification"
    DEVIS_ENVOYE = "DEVIS_ENVOYE", "Devis envoyé"
    PLANIFIEE = "PLANIFIEE", "Planifiée"
    TERMINEE = "TERMINEE", "Terminée"
    REFUSEE = "REFUSEE", "Refusée"


class Demande(models.Model):
    reference = models.CharField(max_length=100, unique=True)
    description = models.TextField(max_length=200)
    type_renovation = models.CharField(
        max_length=11, choices=TypeRenovation.choices
    )
    statut = models.CharField(
        max_length=20, choices=Statut.choices, default=Statut.RECUE
    )
    montant_estime = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    date_creation = models.DateTimeField(auto_now_add=True)
    date_maj = models.DateTimeField(auto_now=True)
    client = models.ForeignKey(
        Client, on_delete=models.PROTECT, related_name="demandes"
    )
    employe = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="demandes"
    )

    def __str__(self):
        return self.reference
