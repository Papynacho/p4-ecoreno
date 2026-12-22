from django.urls import include, path
from rest_framework.routers import SimpleRouter

from .views import DemandeViewSet

router = SimpleRouter(trailing_slash=False)
router.register(prefix="demandes", viewset=DemandeViewSet, basename="demande")

urlpatterns = [
    path("", include(router.urls)),
]
