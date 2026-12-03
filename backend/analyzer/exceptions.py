from rest_framework import status
from rest_framework.exceptions import Throttled
from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """Padroniza resposta HTTP 429 em português para o rate limit do modo demo."""
    if isinstance(exc, Throttled):
        return Response(
            {
                "detail": (
                    "Limite de análises do modo demonstração atingido. "
                    "Aguarde alguns minutos antes de tentar novamente."
                ),
                "retry_after": exc.wait,
            },
            status=status.HTTP_429_TOO_MANY_REQUESTS,
        )
    return exception_handler(exc, context)
