from uuid import uuid4


class Correlacion:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.correlation_id = str(uuid4())
        respuesta = self.get_response(request)
        respuesta["X-Correlation-Id"] = request.correlation_id
        return respuesta
