from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import RegistroUsuarioForm
from registroInmu.models import Inmueble
from registroUsu.models import Contrato
from mantenimiento.models import Mantenimiento
from datetime import date, timedelta
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER
from io import BytesIO

# ---------------------------
# Registro de usuario
# ---------------------------
def registro(request):
    if request.method == 'POST':
        form = RegistroUsuarioForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            tipo = form.cleaned_data.get('tipo_usuario')
            messages.success(request, f'¡Cuenta creada exitosamente para {username} como {tipo}!')
            login(request, user)
            return redirect('login')
        else:
            messages.error(request, 'Por favor corrige los errores en el formulario.')
    else:
        form = RegistroUsuarioForm()
    
    return render(request, 'registroUsu.html', {'form': form})

# ---------------------------
# Login
# ---------------------------
def iniciar_sesion(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'¡Bienvenido {user.first_name}!')
            # Redirección según tipo de usuario
            if hasattr(user, 'profile'):
                if user.profile.tipo_usuario == 'PROPIETARIO':
                    return redirect('panel_propietario')
                elif user.profile.tipo_usuario == 'INQUILINO':
                    return redirect('panel_inquilino')
                else:
                    messages.warning(request, 'Tu perfil no tiene un tipo definido.')
                    return redirect('login')
            else:
                messages.error(request, 'Tu cuenta no tiene un perfil asociado.')
                return redirect('login')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos.')

    return render(request, 'login.html')

# ---------------------------
# Logout
# ---------------------------
@login_required
def cerrar_sesion(request):
    logout(request)
    messages.success(request, 'Has cerrado sesión correctamente.')
    return redirect('login')

# ---------------------------
# Dashboard según rol
# ---------------------------
@login_required
def dashboard(request):
    profile = request.user.profile
    if profile.tipo_usuario == 'PROPIETARIO':
        return redirect('panel_propietario')
    else:
        return redirect('panel_inquilino')

# ---------------------------
# FUNCIÓN PARA CALCULAR NOTIFICACIONES
# ---------------------------
def calcular_notificaciones(contratos):
    """
    Calcula las notificaciones de contratos próximos a vencer y vencidos
    """
    hoy = date.today()
    fecha_limite = hoy + timedelta(days=7)  # 7 días adelante
    
    notificaciones = []
    
    for contrato in contratos:
        if contrato.fecha_fin:
            estado = contrato.estado_actual()
            
            # ❌ CONTRATOS VENCIDOS
            if estado == "Vencido":
                dias_vencido = (hoy - contrato.fecha_fin).days
                notificaciones.append({
                    'tipo': 'vencido',
                    'icono': '❌',
                    'clase': 'alert-danger',
                    'titulo': 'Contrato Vencido',
                    'mensaje': f'El contrato con <strong>{contrato.inquilino_nombre}</strong> venció hace {dias_vencido} día(s).',
                    'contrato': contrato
                })
            
            # ⚠️ CONTRATOS PRÓXIMOS A VENCER (dentro de 7 días)
            elif estado == "Activo" and contrato.fecha_fin <= fecha_limite:
                dias_restantes = (contrato.fecha_fin - hoy).days
                notificaciones.append({
                    'tipo': 'proximo_vencer',
                    'icono': '⚠️',
                    'clase': 'alert-warning',
                    'titulo': 'Contrato Próximo a Vencer',
                    'mensaje': f'El contrato con <strong>{contrato.inquilino_nombre}</strong> vence en {dias_restantes} día(s) ({contrato.fecha_fin.strftime("%d/%m/%Y")}).',
                    'contrato': contrato
                })
    
    return notificaciones

# ---------------------------
# Panel Propietario (CON NOTIFICACIONES)
# ---------------------------
@login_required
def panel_propietario(request):
    profile = request.user.profile
    inmuebles = Inmueble.objects.filter(propietario=request.user)
    contratos = Contrato.objects.filter(usuario_creador=request.user)
    mantenimientos = Mantenimiento.objects.filter(contrato__usuario_creador=request.user)
    
    # 🔔 CALCULAR NOTIFICACIONES
    notificaciones = calcular_notificaciones(contratos)
    
    context = {
        'nombre': request.user.first_name or request.user.username,
        'tipo_usuario': profile.tipo_usuario,
        'inmuebles': inmuebles,
        'contratos': contratos,
        'mantenimientos': mantenimientos,
        'notificaciones': notificaciones,  # ← NUEVO
        'total_notificaciones': len(notificaciones),  # ← NUEVO
    }
    return render(request, 'panel.html', context)

# ---------------------------
# Panel Inquilino
# ---------------------------
@login_required
def panel_inquilino(request):
    profile = request.user.profile
    contratos = Contrato.objects.filter(inquilino_documento=profile.documento_identidad)
    mantenimientos = Mantenimiento.objects.filter(contrato__in=contratos)
    
    context = {
        'nombre': request.user.first_name or request.user.username,
        'tipo_usuario': profile.tipo_usuario,
        'contratos': contratos,
        'mantenimientos': mantenimientos,
    }
    return render(request, 'panel_inquilino.html', context)

# ---------------------------
# Perfil de usuario
# ---------------------------
@login_required
def perfil(request):
    return render(request, 'perfil.html')

# ---------------------------
# Home (base)
# ---------------------------
@login_required
def home(request):
    return render(request, 'base.html')

# ---------------------------
# Contratos
# ---------------------------
@login_required
def crear_contrato(request):
    if request.method == 'POST':
        try:
            contrato = Contrato.objects.create(
                propietario_nombre = request.POST.get('propietario_nombre'),
                propietario_documento = request.POST.get('propietario_documento'),
                propietario_telefono = request.POST.get('propietario_telefono'),
                propietario_email = request.POST.get('propietario_email'),
                inquilino_nombre = request.POST.get('inquilino_nombre'),
                inquilino_documento = request.POST.get('inquilino_documento'),
                inquilino_telefono = request.POST.get('inquilino_telefono'),
                inquilino_email = request.POST.get('inquilino_email'),
                inmueble_direccion = request.POST.get('inmueble_direccion'),
                inmueble_ciudad = request.POST.get('inmueble_ciudad'),
                inmueble_tipo = request.POST.get('inmueble_tipo'),
                inmueble_descripcion = request.POST.get('inmueble_descripcion'),
                fecha_inicio = request.POST.get('fecha_inicio'),
                fecha_fin = request.POST.get('fecha_fin'),
                canon_mensual = request.POST.get('canon_mensual'),
                deposito = request.POST.get('deposito') or 0,
                dia_pago = request.POST.get('dia_pago'),
                servicios_incluidos = request.POST.get('servicios_incluidos'),
                clausulas_especiales = request.POST.get('clausulas_especiales'),
                usuario_creador = request.user
            )
            messages.success(request, '¡Contrato creado exitosamente!')
            return redirect('lista_contratos')
        except Exception as e:
            messages.error(request, f'Error al crear el contrato: {str(e)}')
    return render(request, 'crear_contrato.html')

@login_required
def lista_contratos(request):
    contratos = Contrato.objects.filter(usuario_creador=request.user)
    context = {
        'contratos': contratos,
        'today': date.today()
    }
    return render(request, 'lista_contratos.html', context)

@login_required
def cambiar_estado_contrato(request, id):
    contrato = get_object_or_404(Contrato, id=id, usuario_creador=request.user)
    if request.method == 'POST':
        contrato.estado_actual = 'Finalizado' if contrato.estado_actual == 'Activo' else 'Activo'
        contrato.save()
        messages.success(request, f'✅ Contrato {"desactivado" if contrato.estado_actual=="Finalizado" else "activado"} correctamente')
    return redirect('lista_contratos')

# ---------------------------
# Reporte PDF de contratos activos
# ---------------------------
@login_required
def generar_reporte_contratos_activos(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="reporte_contratos_activos.pdf"'
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=50, bottomMargin=30)
    elementos = []
    estilos = getSampleStyleSheet()
    estilo_titulo = ParagraphStyle('CustomTitle', parent=estilos['Heading1'], fontSize=24,
                                   textColor=colors.HexColor('#50a5cf'), spaceAfter=30,
                                   alignment=TA_CENTER, fontName='Helvetica-Bold')
    estilo_subtitulo = ParagraphStyle('CustomSubtitle', parent=estilos['Normal'], fontSize=12,
                                      textColor=colors.grey, spaceAfter=20, alignment=TA_CENTER)
    
    elementos.append(Paragraph("REPORTE DE CONTRATOS ACTIVOS", estilo_titulo))
    elementos.append(Paragraph(f"Generado el: {date.today().strftime('%d/%m/%Y')}", estilo_subtitulo))
    elementos.append(Spacer(1, 20))
    
    contratos = Contrato.objects.filter(usuario_creador=request.user)
    contratos_activos = [c for c in contratos if c.estado_actual() == "Activo"]
    
    if not contratos_activos:
        elementos.append(Paragraph("No hay contratos activos para mostrar.", estilos['Normal']))
    else:
        total_contratos = len(contratos_activos)
        total_canon = sum([c.canon_mensual for c in contratos_activos if c.canon_mensual])
        resumen = f"<b>Total de contratos activos:</b> {total_contratos} | <b>Canon mensual total:</b> ${total_canon:,.2f} COP"
        elementos.append(Paragraph(resumen, estilos['Normal']))
        elementos.append(Spacer(1, 20))
        
        for idx, contrato in enumerate(contratos_activos, 1):
            elementos.append(Paragraph(f"<b>CONTRATO #{idx}</b>", estilos['Heading2']))
            elementos.append(Spacer(1, 10))
            datos = [
                ['INFORMACIÓN DEL PROPIETARIO', ''],
                ['Nombre:', contrato.propietario_nombre or 'N/A'],
                ['Documento:', contrato.propietario_documento or 'N/A'],
                ['Teléfono:', contrato.propietario_telefono or 'N/A'],
                ['Email:', contrato.propietario_email or 'N/A'],
                ['', ''],
                ['INFORMACIÓN DEL INQUILINO', ''],
                ['Nombre:', contrato.inquilino_nombre or 'N/A'],
                ['Documento:', contrato.inquilino_documento or 'N/A'],
                ['Teléfono:', contrato.inquilino_telefono or 'N/A'],
                ['Email:', contrato.inquilino_email or 'N/A'],
                ['', ''],
                ['INFORMACIÓN DEL INMUEBLE', ''],
                ['Dirección:', contrato.inmueble_direccion or 'N/A'],
                ['Ciudad:', contrato.inmueble_ciudad or 'N/A'],
                ['Tipo:', contrato.inmueble_tipo or 'N/A'],
                ['Descripción:', contrato.inmueble_descripcion or 'N/A'],
                ['', ''],
                ['CONDICIONES DEL CONTRATO', ''],
                ['Fecha Inicio:', contrato.fecha_inicio.strftime("%d/%m/%Y") if contrato.fecha_inicio else 'N/A'],
                ['Fecha Fin:', contrato.fecha_fin.strftime("%d/%m/%Y") if contrato.fecha_fin else 'N/A'],
                ['Canon Mensual:', f"${contrato.canon_mensual:,.2f} COP" if contrato.canon_mensual else 'N/A'],
                ['Depósito:', f"${contrato.deposito:,.2f} COP" if contrato.deposito else 'N/A'],
                ['Día de Pago:', str(contrato.dia_pago) if contrato.dia_pago else 'N/A'],
                ['Servicios Incluidos:', contrato.servicios_incluidos or 'N/A'],
                ['Estado:', contrato.estado_actual()],
            ]
            tabla = Table(datos, colWidths=[3*inch, 4*inch])
            tabla.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#50a5cf')),
                ('BACKGROUND', (0, 6), (-1, 6), colors.HexColor('#50a5cf')),
                ('BACKGROUND', (0, 12), (-1, 12), colors.HexColor('#50a5cf')),
                ('BACKGROUND', (0, 18), (-1, 18), colors.HexColor('#50a5cf')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('TEXTCOLOR', (0, 6), (-1, 6), colors.white),
                ('TEXTCOLOR', (0, 12), (-1, 12), colors.white),
                ('TEXTCOLOR', (0, 18), (-1, 18), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTNAME', (0, 6), (-1, 6), 'Helvetica-Bold'),
                ('FONTNAME', (0, 12), (-1, 12), 'Helvetica-Bold'),
                ('FONTNAME', (0, 18), (-1, 18), 'Helvetica-Bold'),
                ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ]))
            elementos.append(tabla)
            if idx < len(contratos_activos):
                elementos.append(Spacer(1, 30))
    
    doc.build(elementos)
    pdf = buffer.getvalue()
    buffer.close()
    response.write(pdf)
    return response

# ==========================================
# VISTA DEL CHATBOT 
# ==========================================
@login_required
def chatbot_respuesta(request):
    from django.http import JsonResponse
    from datetime import date, timedelta
    import json
    
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            pregunta = data.get('pregunta', '').lower()
            
            # Obtener contratos del usuario
            contratos = Contrato.objects.filter(usuario_creador=request.user)
            
            respuesta = ""
            
            # PREGUNTA 1: ¿Cuándo vence mi contrato?
            if any(palabra in pregunta for palabra in ['vence', 'vencimiento', 'termina', 'acaba']):
                contratos_activos = [c for c in contratos if c.estado_actual() == 'Activo']
                if contratos_activos:
                    respuesta = "🗓️ <strong>Vencimientos de tus contratos:</strong><br><br>"
                    for contrato in contratos_activos:
                        dias_restantes = (contrato.fecha_fin - date.today()).days
                        respuesta += f"📍 <strong>{contrato.inmueble_direccion}</strong><br>"
                        respuesta += f"   Vence: {contrato.fecha_fin.strftime('%d/%m/%Y')}<br>"
                        respuesta += f"   Faltan: <strong>{dias_restantes} días</strong><br><br>"
                else:
                    respuesta = "❌ No tienes contratos activos en este momento."
            
            # PREGUNTA 2: ¿Cuánto debo de renta?
            elif any(palabra in pregunta for palabra in ['debo', 'renta', 'pagar', 'canon', 'arriendo']):
                contratos_activos = [c for c in contratos if c.estado_actual() == 'Activo']
                if contratos_activos:
                    respuesta = "💵 <strong>Tus pagos de renta:</strong><br><br>"
                    total = 0
                    for contrato in contratos_activos:
                        respuesta += f"📍 <strong>{contrato.inmueble_direccion}</strong><br>"
                        respuesta += f"   Canon: <strong>${contrato.canon_mensual:,.0f}</strong><br>"
                        respuesta += f"   Día de pago: {contrato.dia_pago}<br><br>"
                        total += float(contrato.canon_mensual)
                    respuesta += f"<strong>💰 Total mensual: ${total:,.0f}</strong>"
                else:
                    respuesta = "❌ No tienes contratos activos con pagos pendientes."
            
            # PREGUNTA 3: ¿Cuál es mi próximo pago?
            elif any(palabra in pregunta for palabra in ['próximo', 'proximo', 'siguiente', 'cuando pago']):
                contratos_activos = [c for c in contratos if c.estado_actual() == 'Activo']
                if contratos_activos:
                    hoy = date.today()
                    respuesta = "📅 <strong>Próximos pagos:</strong><br><br>"
                    for contrato in contratos_activos:
                        dia_pago = contrato.dia_pago
                        # Calcular próxima fecha de pago
                        if hoy.day <= dia_pago:
                            proximo_pago = date(hoy.year, hoy.month, dia_pago)
                        else:
                            if hoy.month == 12:
                                proximo_pago = date(hoy.year + 1, 1, dia_pago)
                            else:
                                proximo_pago = date(hoy.year, hoy.month + 1, dia_pago)
                        
                        dias_faltan = (proximo_pago - hoy).days
                        respuesta += f"📍 <strong>{contrato.inmueble_direccion}</strong><br>"
                        respuesta += f"   Fecha: {proximo_pago.strftime('%d/%m/%Y')}<br>"
                        respuesta += f"   Monto: <strong>${contrato.canon_mensual:,.0f}</strong><br>"
                        respuesta += f"   Faltan: <strong>{dias_faltan} días</strong><br><br>"
                else:
                    respuesta = "❌ No tienes pagos programados."
            
            # PREGUNTA 4: ¿Cuántos inmuebles tengo registrados?
            elif any(palabra in pregunta for palabra in ['inmuebles', 'propiedades', 'cuantos', 'cuántos', 'tengo']):
                total_contratos = contratos.count()
                activos = len([c for c in contratos if c.estado_actual() == 'Activo'])
                vencidos = len([c for c in contratos if c.estado_actual() == 'Vencido'])
                finalizados = len([c for c in contratos if c.estado_actual() == 'Finalizado'])
                
                respuesta = f"🏘️ <strong>Resumen de tus inmuebles:</strong><br><br>"
                respuesta += f"📊 Total de contratos: <strong>{total_contratos}</strong><br>"
                respuesta += f"✅ Activos: <strong>{activos}</strong><br>"
                respuesta += f"⏰ Vencidos: <strong>{vencidos}</strong><br>"
                respuesta += f"🔒 Finalizados: <strong>{finalizados}</strong><br><br>"
                
                if activos > 0:
                    respuesta += "<strong>Inmuebles activos:</strong><br>"
                    for contrato in contratos:
                        if contrato.estado_actual() == 'Activo':
                            respuesta += f"• {contrato.inmueble_direccion} - {contrato.inmueble_ciudad}<br>"
            
            # PREGUNTA 5: ¿Hay mantenimientos programados?
            elif any(palabra in pregunta for palabra in ['mantenimiento', 'reparación', 'reparacion', 'arreglo']):
                respuesta = "🔧 <strong>Mantenimientos:</strong><br><br>"
                respuesta += "ℹ️ Actualmente no hay mantenimientos programados en el sistema.<br><br>"
                respuesta += "💡 <strong>Tip:</strong> Contacta a tu propietario o administrador para reportar cualquier problema."
            
            # RESPUESTA POR DEFECTO
            else:
                respuesta = """
                🤖 <strong>Puedo ayudarte con estas preguntas:</strong><br><br>
                1️⃣ ¿Cuándo vence mi contrato?<br>
                2️⃣ ¿Cuánto debo de renta?<br>
                3️⃣ ¿Cuál es mi próximo pago?<br>
                4️⃣ ¿Cuántos inmuebles tengo registrados?<br>
                5️⃣ ¿Hay mantenimientos programados?<br><br>
                💬 Escribe tu pregunta de forma natural.
                """
            
            return JsonResponse({'respuesta': respuesta})
        
        except Exception as e:
            return JsonResponse({'error': f'Error al procesar la pregunta: {str(e)}'}, status=500)
    
    return JsonResponse({'error': 'Método no permitido'}, status=400)