import requests
from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import Ticket, Usuario
from .serializers import TicketSerializer, UsuarioSerializer


class TicketViewSet(viewsets.ModelViewSet):
    """
    API RESTful para gestión completa (CRUD) de Tickets de Soporte TI.
    Métodos soportados: GET, POST, PUT, PATCH, DELETE.
    """
    queryset = Ticket.objects.select_related('usuario', 'categoria', 'prioridad', 'estado').all()
    serializer_class = TicketSerializer
    permission_classes = [IsAuthenticated]


class UsuarioViewSet(viewsets.ModelViewSet):
    """
    API RESTful para administración de Usuarios del sistema.
    """
    queryset = Usuario.objects.select_related('rol').all()
    serializer_class = UsuarioSerializer
    permission_classes = [IsAuthenticated]


class RecursosEducativosAPIView(APIView):
    """
    Consumo e integración de API Externa (Open Library API)
    para obtener bibliografía y recursos abiertos sobre Ciberseguridad (ODS 4).
    """
    permission_classes = [AllowAny]

    def get(self, request):
        tema = request.query_params.get('tema', 'cybersecurity')
        url_externa = "https://openlibrary.org/search.json"
        params = {
            'q': tema,
            'limit': 5
        }
        headers = {
            'Accept': 'application/json',
            'User-Agent': 'HelpDesk-INACAP-Proyecto/1.0'
        }

        try:
            respuesta = requests.get(url_externa, params=params, headers=headers, timeout=6)
            respuesta.raise_for_status()
            datos_crudos = respuesta.json()

            libros_formateados = []
            for doc in datos_crudos.get('docs', []):
                libros_formateados.append({
                    'titulo': doc.get('title', 'Sin título'),
                    'autores': doc.get('author_name', ['Autor desconocido']),
                    'anio_publicacion': doc.get('first_publish_year', 'N/A'),
                    'enlace_referencia': f"https://openlibrary.org{doc.get('key', '')}"
                })

            return Response({
                'estado': 'exito',
                'fuente_externa': 'Open Library Search API',
                'ods_vinculado': 'ODS 4 - Educación de Calidad',
                'total_resultados': len(libros_formateados),
                'recursos': libros_formateados
            }, status=status.HTTP_200_OK)

        except requests.exceptions.RequestException as e:
            return Response({
                'estado': 'error',
                'mensaje': 'No fue posible conectar con el proveedor externo Open Library.',
                'detalle_tecnico': str(e)
            }, status=status.HTTP_502_BAD_GATEWAY)