from decimal import Decimal


from django.core.management.base import BaseCommand

from accounts.models import User
from demandes.models import Client, Demande, Statut, TypeRenovation

PASSWORD = "123"


class Command(BaseCommand):
    help = "Create demo data: admin, employees, clients and demandes."

    def handle(self, *args, **options):
        comptes = [
            ("admin@test.com", "admin", PASSWORD, "ADMIN"),
            ("paul@test.com", "Paul", PASSWORD, "EMPLOYE"),
            ("pierre@test.com", "Pierre", PASSWORD, "EMPLOYE"),
        ]

        for email, nom, password, role in comptes:
            if User.objects.filter(email=email).exists():
                self.stdout.write(f"Compte existant: {email}")
                continue
            if role == "ADMIN":
                User.objects.create_superuser(email, nom, password)
                self.stdout.write(f"Compte ADMIN créé: {email}")
            else:
                User.objects.create_user(email, nom, password)
                self.stdout.write(f"Compte EMPLOYE créé: {email}")

        clients = [
            (
                "Famille Durand",
                "durand@client.test",
                "0381000001",
                "12 rue des Lilas, 25000 Besançon",
            ),
            (
                "Mme Bernard",
                "bernard@client.test",
                "",
                "8 avenue de la Gare, 25000 Besançon",
            ),
            (
                "M. Lefèvre",
                "lefevre@client.test",
                "",
                "3 chemin des Vignes, 25870 Chatillon-le-Duc",
            ),
        ]
        clients_en_base = {}
        for nom, email, telephone, adresse_logement in clients:
            client, created = Client.objects.get_or_create(
                email=email,
                defaults={
                    "nom": nom,
                    "telephone": telephone,
                    "adresse_logement": adresse_logement,
                },
            )
            clients_en_base[email] = client
            if created:
                self.stdout.write(f"Client créé: {nom}")
            else:
                self.stdout.write(f"Client existant: {nom}")

        demandes = [
            (
                "2026-12-0001",
                "Isolation des combles perdus",
                TypeRenovation.ISOLATION,
                Statut.RECUE,
                None,
                "durand@client.test",
                "paul@test.com",
            ),
            (
                "2026-12-0002",
                "Remplacement de la chaudière fioul par une pompe à chaleur",
                TypeRenovation.CHAUFFAGE,
                Statut.EN_QUALIFICATION,
                Decimal("9500.00"),
                "bernard@client.test",
                "pierre@test.com",
            ),
            (
                "2026-12-0003",
                "Installation d'une VMC double flux",
                TypeRenovation.VENTILATION,
                Statut.DEVIS_ENVOYE,
                Decimal("4200.00"),
                "lefevre@client.test",
                "paul@test.com",
            ),
            (
                "2026-12-0004",
                "Remplacement de six fenêtres en simple vitrage",
                TypeRenovation.MENUISERIES,
                Statut.PLANIFIEE,
                Decimal("7800.00"),
                "durand@client.test",
                "pierre@test.com",
            ),
            (
                "2026-12-0005",
                "Isolation des murs par l'extérieur",
                TypeRenovation.ISOLATION,
                Statut.TERMINEE,
                Decimal("12500.00"),
                "bernard@client.test",
                "paul@test.com",
            ),
            (
                "2026-12-0006",
                "Projet de véranda avec rénovation énergétique",
                TypeRenovation.AUTRE,
                Statut.REFUSEE,
                Decimal("15000.00"),
                "lefevre@client.test",
                "pierre@test.com",
            ),
        ]

        for (
            reference,
            description,
            type_renovation,
            statut,
            montant_estime,
            email_client,
            email_employe,
        ) in demandes:
            demande, created = Demande.objects.get_or_create(
                reference=reference,
                defaults={
                    "description": description,
                    "type_renovation": type_renovation,
                    "statut": statut,
                    "montant_estime": montant_estime,
                    "client": clients_en_base[email_client],
                    "employe": User.objects.get(email=email_employe),
                },
            )
            if created:
                self.stdout.write(f"Demande créé: {reference}")
            else:
                self.stdout.write(f"Demande existante: {reference}")
