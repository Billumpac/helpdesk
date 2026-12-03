from rest_framework import serializers
from django.contrib.auth.hashers import make_password
from .models import Ticket, Usuario, Categoria, Prioridad, Estado, Rol


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ['id', 'nombre']


class PrioridadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prioridad
        fields = ['id', 'nombre']


class EstadoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Estado
        fields = ['id', 'nombre']


class TicketSerializer(serializers.ModelSerializer):
    # Campos de solo lectura para mostrar nombres legibles en el JSON
    usuario_nombre = serializers.CharField(source='usuario.username', read_only=True)
    categoria_nombre = serializers.CharField(source='categoria.nombre', read_only=True)
    prioridad_nombre = serializers.CharField(source='prioridad.nombre', read_only=True)
    estado_nombre = serializers.CharField(source='estado.nombre', read_only=True)

    class Meta:
        model = Ticket
        fields = [
            'id', 'titulo', 'descripcion', 'fecha_inicio_incidencia',
            'fecha_creacion', 'imagen_adjunta',
            'usuario', 'usuario_nombre',
            'categoria', 'categoria_nombre',
            'prioridad', 'prioridad_nombre',
            'estado', 'estado_nombre'
        ]
        read_only_fields = ['id', 'fecha_creacion']

    def validate_titulo(self, value):
        if len(value.strip()) < 5:
            raise serializers.ValidationError("El título del ticket debe tener al menos 5 caracteres.")
        return value.strip()


class UsuarioSerializer(serializers.ModelSerializer):
    rol_nombre = serializers.CharField(source='rol.nombre', read_only=True)

    class Meta:
        model = Usuario
        fields = ['id', 'username', 'email', 'password', 'rol', 'rol_nombre', 'fecha_registro']
        extra_kwargs = {
            'password': {'write_only': True}  # Nunca expone el hash de contraseña en respuestas GET
        }

    def create(self, validated_data):
        validated_data['password'] = make_password(validated_data['password'])
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if 'password' in validated_data:
            validated_data['password'] = make_password(validated_data['password'])
        return super().update(instance, validated_data)