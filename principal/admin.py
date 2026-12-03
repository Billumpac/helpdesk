from django.contrib import admin
from .models import Ticket, Categoria, Prioridad, Estado, Rol, Usuario, ArticuloCiberseguridad

@admin.register(Rol)
class RolAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'descripcion')
    search_fields = ('nombre',)

@admin.register(Estado)
class EstadoAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre')

@admin.register(Prioridad)
class PrioridadAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'nivel_urgencia')

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'descripcion')
    search_fields = ('nombre',)

@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ('id', 'username', 'email', 'rol', 'fecha_registro')
    list_filter = ('rol',)
    search_fields = ('username', 'email')

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'titulo', 'categoria', 'prioridad', 'estado', 'usuario', 'fecha_creacion')
    list_filter = ('estado', 'prioridad', 'categoria', 'fecha_creacion')
    search_fields = ('titulo', 'descripcion', 'usuario__username')
    ordering = ('-fecha_creacion',)
    list_per_page = 10

@admin.register(ArticuloCiberseguridad)
class ArticuloCiberseguridadAdmin(admin.ModelAdmin):
    list_display = ('id', 'titulo', 'categoria_seguridad', 'fecha_publicacion')
    list_filter = ('categoria_seguridad',)
    search_fields = ('titulo', 'contenido')