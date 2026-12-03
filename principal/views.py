from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.hashers import check_password, make_password
from .models import Ticket, Categoria, Prioridad, Estado, Usuario, Rol, ArticuloCiberseguridad
import requests

INTENTOS_MAXIMOS = 5

# 1. AUTENTICACIÓN CON PROTECCIÓN ANTI-FUERZA BRUTA Y SQLi
def login_view(request):
    if request.user.is_authenticated or 'usuario_id' in request.session:
        return redirect('ticket_list')

    # Verificación de límite de intentos (Protección Anti-Fuerza Bruta)
    intentos = request.session.get('intentos_fallidos', 0)
    if intentos >= INTENTOS_MAXIMOS:
        messages.error(request, "⚠️ Cuenta bloqueada temporalmente por múltiples intentos fallidos.")
        return render(request, 'principal/login.html')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        if username and password:
            # A. Intento vía Auth Nativo de Django
            user_auth = authenticate(request, username=username, password=password)
            if user_auth is not None:
                login(request, user_auth)
                request.session['intentos_fallidos'] = 0 # Resetea contador
                request.session['usuario_id'] = user_auth.id
                request.session['usuario_name'] = user_auth.username
                messages.success(request, f"¡Bienvenido/a, {user_auth.username}!")
                return redirect('ticket_list')

            # B. Intento vía Modelo Personalizado (ORM Parameterized Query - Anti SQLi)
            user_obj = Usuario.objects.filter(username=username).first()
            if user_obj and check_password(password, user_obj.password):
                request.session['intentos_fallidos'] = 0
                request.session['usuario_id'] = user_obj.id
                request.session['usuario_name'] = user_obj.username
                messages.success(request, f"¡Bienvenido/a, {user_obj.username}!")
                return redirect('ticket_list')

            # Incremento de intentos fallidos
            request.session['intentos_fallidos'] = intentos + 1
            intentos_restantes = INTENTOS_MAXIMOS - (intentos + 1)
            messages.error(request, f"Credenciales incorrectas. Intentos restantes: {intentos_restantes}")
        else:
            messages.error(request, "Por favor completa todos los campos.")

    return render(request, 'principal/login.html')


# 2. CIERRE DE SESIÓN SEGURO
def logout_view(request):
    logout(request)
    request.session.flush() # Destrucción total de datos de sesión y cookies asociadas
    messages.info(request, "Has cerrado sesión de forma segura.")
    return redirect('login')


# 3. DASHBOARD / LISTADO DE TICKETS (Vista Protegida)
def ticket_list(request):
    if 'usuario_id' not in request.session and not request.user.is_authenticated:
        messages.warning(request, "Acceso no autorizado. Por favor inicia sesión.")
        return redirect('login')
        
    tickets = Ticket.objects.select_related('prioridad', 'estado', 'categoria', 'usuario').all()
    usuario_nombre = request.session.get('usuario_name') or request.user.username

    return render(request, 'principal/ticket_list.html', {
        'tickets': tickets,
        'usuario': usuario_nombre
    })


# 4. CREACIÓN DE TICKETS (Vista Protegida con soporte para Evidencias y Fecha)
def ticket_create(request):
    if 'usuario_id' not in request.session and not request.user.is_authenticated:
        messages.warning(request, "Acceso denegado. Inicia sesión para continuar.")
        return redirect('login')

    if request.method == 'POST':
        titulo = request.POST.get('titulo', '').strip()
        descripcion = request.POST.get('descripcion', '').strip()
        prioridad_id = request.POST.get('prioridad')
        categoria_id = request.POST.get('categoria')
        fecha_inicio = request.POST.get('fecha_inicio_incidencia') or None
        imagen = request.FILES.get('imagen_adjunta')

        if not titulo or not descripcion:
            messages.error(request, "El título y la descripción son obligatorios.")
            return render(request, 'principal/ticket_form.html', {
                'prioridades': Prioridad.objects.all(),
                'categorias': Categoria.objects.all()
            })

        usuario_id = request.session.get('usuario_id')
        user = get_object_or_404(Usuario, id=usuario_id) if usuario_id else Usuario.objects.first()
        prioridad = get_object_or_404(Prioridad, id=prioridad_id) if prioridad_id else Prioridad.objects.first()
        estado_inicial = Estado.objects.filter(nombre='Abierto').first() or Estado.objects.first()
        categoria = Categoria.objects.filter(id=categoria_id).first() if categoria_id else None

        Ticket.objects.create(
            titulo=titulo,
            descripcion=descripcion,
            fecha_inicio_incidencia=fecha_inicio,
            imagen_adjunta=imagen,
            usuario=user,
            prioridad=prioridad,
            estado=estado_inicial,
            categoria=categoria
        )
        messages.success(request, "Ticket registrado con éxito en MariaDB.")
        return redirect('ticket_list')

    return render(request, 'principal/ticket_form.html', {
        'prioridades': Prioridad.objects.all(),
        'categorias': Categoria.objects.all()
    })


# 5. DETALLE COMPLETO DEL TICKET (Vista Protegida)
def ticket_detail(request, ticket_id):
    if 'usuario_id' not in request.session and not request.user.is_authenticated:
        messages.warning(request, "Acceso denegado. Inicia sesión para continuar.")
        return redirect('login')

    # Consulta optimizada mediante ORM (trae relaciones en 1 sola consulta SQL)
    ticket = get_object_or_404(
        Ticket.objects.select_related('usuario', 'categoria', 'prioridad', 'estado'),
        id=ticket_id
    )

    return render(request, 'principal/ticket_detail.html', {
        'ticket': ticket
    })


# 6. BASE DE CONOCIMIENTO - ODS 4 (Vista Protegida)

def conocimiento_list(request):
    if 'usuario_id' not in request.session and not request.user.is_authenticated:
        return redirect('login')
    articulos = ArticuloCiberseguridad.objects.all()

    # Consumo de API Externa para enriquecer la Base de Conocimiento (ODS 4)
    libros_externos = []
    try:
        resp = requests.get(
            "https://openlibrary.org/search.json",
            params={'q': 'cybersecurity', 'limit': 4},
            timeout=4
        )
        if resp.status_code == 200:
            for item in resp.json().get('docs', []):
                libros_externos.append({
                    'titulo': item.get('title'),
                    'autor': item.get('author_name', ['Autor desconocido'])[0],
                    'anio': item.get('first_publish_year', 'N/A'),
                    'url': f"https://openlibrary.org{item.get('key', '')}"
                })
    except Exception:
        libros_externos = []

    return render(request, 'principal/conocimiento.html', {
        'articulos': articulos,
        'libros_externos': libros_externos
    })

# 7. GESTIÓN DE USUARIOS / EMPLEADOS (SOLO ADMINISTRADORES)

def usuario_list(request):
    usuario_id = request.session.get('usuario_id')
    user_actual = Usuario.objects.filter(id=usuario_id).first()
    
    if not user_actual or user_actual.rol.nombre.lower() != 'administrador':
        messages.error(request, "Acceso restringido a Administradores del sistema.")
        return redirect('ticket_list')

    usuarios = Usuario.objects.select_related('rol').all()
    roles = Rol.objects.all()
    return render(request, 'principal/usuario_list.html', {'usuarios': usuarios, 'roles': roles})


def usuario_create(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        rol_id = request.POST.get('rol')

        if Usuario.objects.filter(username=username).exists():
            messages.error(request, f"El nombre de usuario '{username}' ya se encuentra registrado.")
            return redirect('usuario_list')

        rol = get_object_or_404(Rol, id=rol_id)
        Usuario.objects.create(
            username=username,
            email=email,
            password=make_password(password), # Cifrado PBKDF2
            rol=rol
        )
        messages.success(request, f"Trabajador/Usuario '{username}' registrado exitosamente.")
        return redirect('usuario_list')


def usuario_edit(request, usuario_id):
    usuario_id_sesion = request.session.get('usuario_id')
    user_actual = Usuario.objects.filter(id=usuario_id_sesion).first()
    
    if not user_actual or user_actual.rol.nombre.lower() != 'administrador':
        messages.error(request, "Acceso restringido a Administradores del sistema.")
        return redirect('ticket_list')

    usuario_target = get_object_or_404(Usuario, id=usuario_id)

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        rol_id = request.POST.get('rol')
        password = request.POST.get('password', '').strip()

        if Usuario.objects.filter(username=username).exclude(id=usuario_id).exists():
            messages.error(request, f"El nombre de usuario '{username}' ya está ocupado.")
            return redirect('usuario_list')

        usuario_target.username = username
        usuario_target.email = email
        usuario_target.rol = get_object_or_404(Rol, id=rol_id)
        
        if password:
            usuario_target.password = make_password(password)

        usuario_target.save()
        messages.success(request, f"Datos del trabajador '{username}' actualizados correctamente.")
        return redirect('usuario_list')


def usuario_delete(request, usuario_id):
    usuario_id_sesion = request.session.get('usuario_id')
    if usuario_id_sesion == usuario_id:
        messages.error(request, "No puedes eliminar tu propia cuenta de sesión activa.")
        return redirect('usuario_list')

    user = get_object_or_404(Usuario, id=usuario_id)
    user.delete()
    messages.info(request, f"El usuario '{user.username}' ha sido eliminado.")
    return redirect('usuario_list')