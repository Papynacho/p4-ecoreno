from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

from demandes.services import (
    IdentifiantsInvalides,
    MontantRequis,
    NonAutorise,
    TransitionInterdite,
)

DOMAIN_ERRORS = {
    NonAutorise: (status.HTTP_403_FORBIDDEN, "NON_AUTORISE"),
    TransitionInterdite: (status.HTTP_409_CONFLICT, "TRANSITION_INTERDITE"),
    MontantRequis: (status.HTTP_400_BAD_REQUEST, "MONTANT_REQUIS"),
    IdentifiantsInvalides: (status.HTTP_401_UNAUTHORIZED, "IDENTIFIANTS_INVALIDES"),
}


def custom_exception_handler(exc, context):
    for error_type, (http_status, code) in DOMAIN_ERRORS.items():
        if isinstance(exc, error_type):
            return Response({"code": code, "message": str(exc)}, status=http_status)
    return exception_handler(exc, context)
