from rest_framework import serializers

from accounts.models import User
from demandes.models import Client, Demande, Statut, TypeRenovation


class IdNomSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    nom = serializers.CharField()


class DemandeSerializer(serializers.ModelSerializer):
    type = serializers.CharField(source="type_renovation")
    montantEstime = serializers.DecimalField(
        source="montant_estime", max_digits=10, decimal_places=2
    )
    dateCreation = serializers.DateTimeField(source="date_creation")
    dateMaj = serializers.DateTimeField(source="date_maj")
    client = IdNomSerializer()
    employe = IdNomSerializer()

    class Meta:
        model = Demande
        fields = [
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
        ]


class DemandeFilterSerializer(serializers.Serializer):
    statut = serializers.ChoiceField(choices=Statut.choices, required=False)
    type = serializers.ChoiceField(choices=TypeRenovation.choices, required=False)


class DemandeCreateSerializer(serializers.Serializer):
    clientId = serializers.PrimaryKeyRelatedField(
        queryset=Client.objects.all(), source="client"
    )
    description = serializers.CharField(max_length=500)
    type = serializers.ChoiceField(
        choices=TypeRenovation.choices, source="type_renovation"
    )


class DemandeUpdateSerializer(serializers.Serializer):
    description = serializers.CharField(max_length=500, required=False)
    statut = serializers.ChoiceField(choices=Statut.choices, required=False)
    montantEstime = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        required=False,
        allow_null=True,
        source="montant_estime",
    )
    type = serializers.ChoiceField(
        choices=TypeRenovation.choices,
        required=False,
        source="type_renovation",
    )

    def validate(self, attrs):
        unknown = set(self.initial_data) - set(self.fields)
        if unknown:
            raise serializers.ValidationError(
                f"Unknown fields: {', '.join(sorted(unknown))}"
            )
        if not attrs:
            raise serializers.ValidationError("At least one field must be provided.")
        return attrs


class AssignationSerializer(serializers.Serializer):
    employeId = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), source="employe"
    )


class EmployeSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "nom", "email", "role"]


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    motDePasse = serializers.CharField(source="mot_de_passe", trim_whitespace=False)


class ClientSerializer(serializers.ModelSerializer):
    adresseLogement = serializers.CharField(source="adresse_logement")

    class Meta:
        model = Client
        fields = ["id", "nom", "email", "telephone", "adresseLogement"]


class TokenSerializer(serializers.Serializer):
    token = serializers.CharField()
