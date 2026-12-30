from django.db import transaction
from django.urls import reverse
from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from demandes.models import Client, Demande
from demandes.serializers import (
    AssignationSerializer,
    ClientSerializer,
    DemandeCreateSerializer,
    DemandeFilterSerializer,
    DemandeSerializer,
    DemandeUpdateSerializer,
    EmployeSerializer,
    LoginSerializer,
    TokenSerializer,
)
from demandes.services import (
    changer_assignation,
    changer_statut,
    creer_demande,
    lister_employes,
    modifier_demande,
    se_connecter,
    supprimer_demande,
)


@extend_schema_view(
    list=extend_schema(
        parameters=[DemandeFilterSerializer],
        responses={
            200: DemandeSerializer(many=True),
            400: OpenApiResponse(description="Filtre inconnu"),
            401: OpenApiResponse(description="Authentification requise"),
        },
    ),
    retrieve=extend_schema(
        responses={
            200: DemandeSerializer,
            401: OpenApiResponse(description="Authentification requise"),
            404: OpenApiResponse(description="Demande introuvable"),
        },
    ),
)
class DemandeViewSet(
    mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    queryset = Demande.objects.select_related("client", "employe")
    serializer_class = DemandeSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        filters = DemandeFilterSerializer(data=self.request.query_params)
        filters.is_valid(raise_exception=True)
        statut = filters.validated_data.get("statut")
        if statut:
            queryset = queryset.filter(statut=statut)
        type_renovation = filters.validated_data.get("type")
        if type_renovation:
            queryset = queryset.filter(type_renovation=type_renovation)
        return queryset

    @extend_schema(
        request=DemandeCreateSerializer,
        responses={
            201: DemandeSerializer,
            400: OpenApiResponse(description="Corps invalide"),
            401: OpenApiResponse(description="Authentification requise"),
        },
    )
    def create(self, request):
        serializer = DemandeCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        demande = creer_demande(utilisateur=request.user, **serializer.validated_data)
        location = reverse("demande-detail", args=[demande.pk])
        return Response(
            DemandeSerializer(demande).data,
            status=status.HTTP_201_CREATED,
            headers={"Location": location},
        )

    @extend_schema(
        request=DemandeUpdateSerializer,
        responses={
            200: DemandeSerializer,
            400: OpenApiResponse(description="Corps invalide ou montant requis"),
            401: OpenApiResponse(description="Authentification requise"),
            403: OpenApiResponse(description="Demande non assignée à l'employé"),
            404: OpenApiResponse(description="Demande introuvable"),
            409: OpenApiResponse(description="Transition ou modification interdite"),
        },
    )
    def update(self, request, pk=None):
        demande = self.get_object()
        serializer = DemandeUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        champs = dict(serializer.validated_data)
        nouveau_statut = champs.pop("statut", None)
        with transaction.atomic():
            if champs:
                modifier_demande(demande, request.user, **champs)
            if nouveau_statut:
                changer_statut(demande, nouveau_statut, request.user)
        return Response(DemandeSerializer(demande).data)

    @extend_schema(
        request=AssignationSerializer,
        responses={
            200: DemandeSerializer,
            400: OpenApiResponse(description="Employé inconnu ou corps invalide"),
            401: OpenApiResponse(description="Authentification requise"),
            403: OpenApiResponse(description="Réservé aux administrateurs"),
            404: OpenApiResponse(description="Demande introuvable"),
        },
    )
    @action(detail=True, methods=["put"], url_path="assignation")
    def assignation(self, request, pk=None):
        demande = self.get_object()
        serializer = AssignationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        changer_assignation(demande, serializer.validated_data["employe"], request.user)
        return Response(DemandeSerializer(demande).data)

    @extend_schema(
        responses={
            200: OpenApiResponse(description="Demande supprimée : {code, message}"),
            401: OpenApiResponse(description="Authentification requise"),
            403: OpenApiResponse(description="Réservé aux administrateurs"),
            404: OpenApiResponse(description="Demande introuvable"),
            409: OpenApiResponse(description="Demande terminée ou refusée"),
        },
    )
    def destroy(self, request, pk=None):
        demande = self.get_object()
        supprimer_demande(demande, request.user)
        return Response(
            {"code": "DEMANDE_SUPPRIMEE", "message": "La demande a été supprimée."}
        )


class EmployeViewSet(viewsets.ViewSet):
    @extend_schema(
        responses={
            200: EmployeSerializer(many=True),
            401: OpenApiResponse(description="Authentification requise"),
            403: OpenApiResponse(description="Réservé aux administrateurs"),
        },
    )
    def list(self, request):
        employes = lister_employes(request.user)
        return Response(EmployeSerializer(employes, many=True).data)


@extend_schema(
    request=LoginSerializer,
    responses={
        200: TokenSerializer,
        400: OpenApiResponse(description="Corps invalide"),
        401: OpenApiResponse(description="Email ou mot de passe incorrect"),
    },
)
class LoginView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cle = se_connecter(**serializer.validated_data)
        return Response({"token": cle})


@extend_schema_view(
    list=extend_schema(
        responses={
            200: ClientSerializer(many=True),
            401: OpenApiResponse(description="Authentification requise"),
        },
    ),
    create=extend_schema(
        responses={
            201: ClientSerializer,
            400: OpenApiResponse(description="Corps invalide"),
            401: OpenApiResponse(description="Authentification requise"),
        },
    ),
)
class ClientViewSet(
    mixins.CreateModelMixin, mixins.ListModelMixin, viewsets.GenericViewSet
):
    queryset = Client.objects.order_by("nom")
    serializer_class = ClientSerializer
