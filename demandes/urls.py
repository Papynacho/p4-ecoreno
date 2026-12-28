from django.urls import include, path
from rest_framework.routers import SimpleRouter

from .views import ClientViewSet, DemandeViewSet, EmployeViewSet, LoginView

router = SimpleRouter(trailing_slash=False)
router.register(prefix="demandes", viewset=DemandeViewSet, basename="demande")
router.register("employes", EmployeViewSet, basename="employe")
router.register("clients", ClientViewSet, basename="client")

urlpatterns = [
    path("auth/login", LoginView.as_view(), name="auth-login"),
    path("", include(router.urls)),
]
