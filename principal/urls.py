from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from principal import views, api_views

router = DefaultRouter()
router.register(r'tickets', api_views.TicketViewSet, basename='api_tickets')
router.register(r'usuarios', api_views.UsuarioViewSet, basename='api_usuarios')

urlpatterns = [
    # --- Vistas Web MVT Existentes ---
    path('', views.ticket_list, name='ticket_list'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('tickets/nuevo/', views.ticket_create, name='ticket_create'),
    path('tickets/<int:ticket_id>/', views.ticket_detail, name='ticket_detail'),
    path('conocimiento/', views.conocimiento_list, name='conocimiento_list'),
    path('usuarios/', views.usuario_list, name='usuario_list'),
    path('usuarios/crear/', views.usuario_create, name='usuario_create'),
    path('usuarios/editar/<int:usuario_id>/', views.usuario_edit, name='usuario_edit'),
    path('usuarios/eliminar/<int:usuario_id>/', views.usuario_delete, name='usuario_delete'),

    # --- Endpoints API RESTful (DRF) ---
    path('api/', include(router.urls)),

    # --- Endpoints Autenticación JWT ---
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # --- Endpoint Integración API Externa (ODS 4) ---
    path('api/externa/recursos-ods4/', api_views.RecursosEducativosAPIView.as_view(), name='api_externa_recursos'),
]