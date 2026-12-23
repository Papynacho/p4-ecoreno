from rest_framework import mixins, viewsets

from demandes.models import Demande
from demandes.serializers import DemandeFilterSerializer, DemandeSerializer


class DemandeViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = Demande.objects.select_related("client", "employe")
    serializer_class = DemandeSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        filters = DemandeFilterSerializer(data=self.request.query_params)
        filters.is_valid(raise_exception=True)
        statut = filters.validated_data.get("statut")
        if statut:
            queryset = queryset.filter(statut=statut)
        return queryset
