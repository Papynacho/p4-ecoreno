from rest_framework import mixins, viewsets

from demandes.models import Demande
from demandes.serializers import DemandeSerializer


class DemandeViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = Demande.objects.all()
    serializer_class = DemandeSerializer
