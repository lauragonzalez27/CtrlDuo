from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from datetime import date

class TipoUsuario(models.TextChoices):
    PROPIETARIO = 'PROPIETARIO', 'Propietario'
    INQUILINO = 'INQUILINO', 'Inquilino'

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    
    # Tipo de usuario
    tipo_usuario = models.CharField(
        max_length=20,
        choices=TipoUsuario.choices,
        default=TipoUsuario.INQUILINO,
        verbose_name='Tipo de usuario'
    )
    
    # Información básica
    telefono = models.CharField(max_length=15, blank=True, null=True, verbose_name='Teléfono')
    documento_identidad = models.CharField(max_length=20, unique=True, verbose_name='Documento de identidad')
    tipo_documento = models.CharField(
        max_length=10,
        choices=[
            ('CC', 'Cédula de Ciudadanía'),
            ('CE', 'Cédula de Extranjería'),
            ('PASAPORTE', 'Pasaporte'),
        ],
        default='CC',
        verbose_name='Tipo de documento'
    )
    direccion = models.CharField(max_length=255, blank=True, null=True, verbose_name='Dirección')
    ciudad = models.CharField(max_length=100, blank=True, null=True, verbose_name='Ciudad')
    
    # Información adicional
    fecha_registro = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)
    
    def __str__(self):
        return f'{self.user.get_full_name()} - {self.get_tipo_usuario_display()}'
    
    class Meta:
        verbose_name = 'Perfil de Usuario'
        verbose_name_plural = 'Perfiles de Usuarios'

# Señales para crear el perfil automáticamente
@receiver(post_save, sender=User)
def crear_perfil_usuario(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def guardar_perfil_usuario(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()

# -----------------------------
# MODELO CONTRATO ACTUALIZADO
# -----------------------------
class Contrato(models.Model):
    # Información del Propietario
    propietario_nombre = models.CharField(max_length=200, verbose_name="Nombre del Propietario", blank=True, null=True)
    propietario_documento = models.CharField(max_length=50, verbose_name="Documento Propietario", blank=True, null=True)
    propietario_telefono = models.CharField(max_length=20, verbose_name="Teléfono Propietario", blank=True, null=True)
    propietario_email = models.EmailField(verbose_name="Email Propietario", blank=True, null=True)
    
    # Información del Inquilino
    inquilino_nombre = models.CharField(max_length=200, verbose_name="Nombre del Inquilino", blank=True, null=True)
    inquilino_documento = models.CharField(max_length=50, verbose_name="Documento Inquilino", blank=True, null=True)
    inquilino_telefono = models.CharField(max_length=20, verbose_name="Teléfono Inquilino", blank=True, null=True)
    inquilino_email = models.EmailField(verbose_name="Email Inquilino", blank=True, null=True)
    
    # Información del Inmueble
    inmueble_direccion = models.CharField(max_length=300, verbose_name="Dirección del Inmueble", blank=True, null=True)
    inmueble_ciudad = models.CharField(max_length=100, verbose_name="Ciudad", blank=True, null=True)
    inmueble_tipo = models.CharField(max_length=50, verbose_name="Tipo de Inmueble", blank=True, null=True)
    inmueble_descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción del Inmueble")
    
    # Condiciones del Contrato
    fecha_inicio = models.DateField(verbose_name="Fecha de Inicio", blank=True, null=True)
    fecha_fin = models.DateField(verbose_name="Fecha de Finalización", blank=True, null=True)
    canon_mensual = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Canon Mensual", blank=True, null=True)
    deposito = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True, verbose_name="Depósito")
    dia_pago = models.IntegerField(verbose_name="Día de Pago", blank=True, null=True)
    
    # Información Adicional
    servicios_incluidos = models.TextField(blank=True, null=True, verbose_name="Servicios Incluidos")
    clausulas_especiales = models.TextField(blank=True, null=True, verbose_name="Cláusulas Especiales")
    
    # Metadatos
    usuario_creador = models.ForeignKey(User, on_delete=models.CASCADE, related_name='contratos_creados')
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)

    # Estado manual (solo si se finaliza)
    estado = models.CharField(max_length=20, default="Activo", verbose_name="Estado")

    class Meta:
        verbose_name = "Contrato"
        verbose_name_plural = "Contratos"
        ordering = ['-fecha_creacion']
    
    def __str__(self):
        return f"Contrato: {self.propietario_nombre} - {self.inquilino_nombre}"

    # 🔹 Lógica automática del estado
    def estado_actual(self):
        hoy = date.today()
        if self.estado == "Finalizado":
            return "Finalizado"
        elif self.fecha_inicio and self.fecha_fin:
            if self.fecha_inicio <= hoy <= self.fecha_fin:
                return "Activo"
            elif hoy > self.fecha_fin:
                return "Vencido"
            elif hoy < self.fecha_inicio:
                return "Pendiente"
        return "Sin definir"
