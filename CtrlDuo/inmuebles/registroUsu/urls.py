from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('registro/', views.registro, name='registro'),
    path('login/', views.iniciar_sesion, name='login'),
    path('logout/', views.cerrar_sesion, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('perfil/', views.perfil, name='perfil'),
    path('panel_propietario/', views.panel_propietario, name='panel_propietario'),
    path('panel_inquilino/', views.panel_inquilino, name='panel_inquilino'),
    path('crear-contrato/', views.crear_contrato, name='crear_contrato'), #NUEVA RUTA
    path('contratos/', views.lista_contratos, name='lista_contratos'),# NUEVA RUTA
    path('contrato/<int:id>/cambiar_estado/', views.cambiar_estado_contrato, name='cambiar_estado_contrato'),
    path('contratos/reporte-activos/', views.generar_reporte_contratos_activos, name='reporte_contratos_activos'),
    path('chatbot/', views.chatbot_respuesta, name='chatbot_respuesta'),  # ← NUEVA LÍNEA
    
]