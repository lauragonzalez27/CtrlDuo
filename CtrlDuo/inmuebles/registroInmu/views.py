from django.shortcuts import render, get_object_or_404, redirect
from .models import Inmueble
from .forms import InmuebleForm
# Create your views here.
#vistas valentina 
from registroUsu.models import Contrato, Profile
from django.contrib.auth.decorators import login_required

def registrar_inmueble(request):
    if request.method == 'POST':
        form = InmuebleForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('listar_inmuebles')
    else:
        form = InmuebleForm()
    return render(request, 'registro.html', {'form': form})

def listar_inmuebles(request):
    inmuebles = Inmueble.objects.all()
    return render(request, 'listarInmuebles.html', {'inmuebles': inmuebles})



