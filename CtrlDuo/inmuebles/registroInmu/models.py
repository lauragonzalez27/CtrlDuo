from django.db import models
# Create your models here.
from django.db import models
from django.contrib.auth.models import User
#modelo valentina 
from registroUsu.models import Contrato
from registroUsu.models import Profile

class Inmueble(models.Model):
    propietario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='inmuebles')
    nombre = models.CharField(max_length=100)
    direccion = models.CharField(max_length=255)
    ciudad = models.CharField(max_length=100)
    tipo = models.CharField(
        max_length=50,
        choices=[
            ('APARTAMENTO', 'Apartamento'),
            ('CASA', 'Casa'),
            ('LOCAL', 'Local'),
            ('OFICINA', 'Oficina'),
        ]
    )
    descripcion = models.TextField(blank=True, null=True)
    valor_arriendo = models.DecimalField(max_digits=10, decimal_places=2)
    disponible = models.BooleanField(default=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre} - {self.ciudad}"


