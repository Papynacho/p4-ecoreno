from rest_framework import mixins, viewsets

from demandes.models import Demande


class DemandeViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = Demande.objects.all()
