from django.db import models
from registroUsu.models import Contrato
from registroUsu.models import Profile

# Create your models here.

#modelo valentina 
class Mantenimiento(models.Model):
    contrato = models.ForeignKey(Contrato, on_delete=models.CASCADE, related_name='mantenimientos')
    descripcion = models.TextField()
    fecha_solicitud = models.DateTimeField(auto_now_add=True)
    fecha_resolucion = models.DateTimeField(blank=True, null=True)
    estado = models.CharField(
        max_length=20,
        choices=[
            ('PENDIENTE', 'Pendiente'),
            ('EN_PROCESO', 'En Proceso'),
            ('RESUELTO', 'Resuelto')
        ],
        default='PENDIENTE'
    )
    comentarios = models.TextField(blank=True, null=True)

    def _str_(self):
        return f"Mantenimiento {self.id} - {self.estado}"

class Mensaje(models.Model):
    contrato = models.ForeignKey(Contrato, on_delete=models.CASCADE, related_name='mensajes', blank=True, null=True)
    remitente = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='mensajes_enviados')
    destinatario = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='mensajes_recibidos')
    mensaje = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)
    leido = models.BooleanField(default=False)

    def _str_(self):
        return f"De {self.remitente} a {self.destinatario} - {self.fecha}"