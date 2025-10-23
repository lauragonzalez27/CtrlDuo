from django import forms
from .models import Inmueble

class InmuebleForm(forms.ModelForm):
    class Meta:
        model = Inmueble
        fields = ['nombre', 'direccion', 'ciudad', 'tipo', 'descripcion', 'valor_arriendo', 'disponible']