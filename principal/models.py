from django.db import models

class Rol(models.Model):
    nombre = models.CharField(unique=True, max_length=50)
    descripcion = models.CharField(max_length=150, blank=True, null=True)

    class Meta:
        db_table = 'roles'
        verbose_name = 'Rol'
        verbose_name_plural = 'Roles'

    def __str__(self):
        return self.nombre


class Estado(models.Model):
    nombre = models.CharField(unique=True, max_length=50)

    class Meta:
        db_table = 'estados'
        verbose_name = 'Estado'
        verbose_name_plural = 'Estados'

    def __str__(self):
        return self.nombre


class Prioridad(models.Model):
    nombre = models.CharField(unique=True, max_length=50)
    nivel_urgencia = models.IntegerField(blank=True, null=True, default=1)

    class Meta:
        db_table = 'prioridades'
        verbose_name = 'Prioridad'
        verbose_name_plural = 'Prioridades'

    def __str__(self):
        return self.nombre


class Categoria(models.Model):
    nombre = models.CharField(unique=True, max_length=50)
    descripcion = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'categorias'
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'

    def __str__(self):
        return self.nombre


# --- TABLAS PRINCIPALES ---

class Usuario(models.Model):
    username = models.CharField(unique=True, max_length=50)
    email = models.CharField(unique=True, max_length=100)
    password = models.CharField(max_length=255)
    rol = models.ForeignKey(Rol, on_delete=models.RESTRICT, db_column='rol_id')
    fecha_registro = models.DateTimeField(blank=True, null=True, auto_now_add=True)

    class Meta:
        db_table = 'usuarios'
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'

    def __str__(self):
        return f"{self.username} ({self.rol.nombre})"


class Ticket(models.Model):
    titulo = models.CharField(max_length=150)
    descripcion = models.TextField()
    fecha_creacion = models.DateTimeField(blank=True, null=True, auto_now_add=True)
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, db_column='usuario_id', related_name='tickets')
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, blank=True, null=True, db_column='categoria_id')
    prioridad = models.ForeignKey(Prioridad, on_delete=models.RESTRICT, db_column='prioridad_id')
    estado = models.ForeignKey(Estado, on_delete=models.RESTRICT, db_column='estado_id')

    class Meta:
        db_table = 'tickets'
        verbose_name = 'Ticket'
        verbose_name_plural = 'Tickets'

    def __str__(self):
        return f"#{self.id} - {self.titulo}"


class ArticuloCiberseguridad(models.Model):
    titulo = models.CharField(max_length=150)
    contenido = models.TextField()
    categoria_seguridad = models.CharField(max_length=50)
    icono_bootstrap = models.CharField(max_length=50, blank=True, null=True, default='bi-shield-check')
    fecha_publicacion = models.DateTimeField(blank=True, null=True, auto_now_add=True)
    autor = models.ForeignKey(Usuario, on_delete=models.SET_NULL, blank=True, null=True, db_column='autor_id')

    class Meta:
        db_table = 'articulos_ciberseguridad'
        verbose_name = 'Artículo de Ciberseguridad'
        verbose_name_plural = 'Artículos de Ciberseguridad'

    def __str__(self):
        return f"[{self.categoria_seguridad}] {self.titulo}"

class Ticket(models.Model):
    titulo = models.CharField(max_length=150)
    descripcion = models.TextField()
    fecha_inicio_incidencia = models.DateTimeField(blank=True, null=True) # Cuándo comenzó el problema
    imagen_adjunta = models.ImageField(upload_to='tickets_evidencias/', blank=True, null=True) # Evidencia visual
    fecha_creacion = models.DateTimeField(blank=True, null=True, auto_now_add=True)
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, db_column='usuario_id', related_name='tickets')
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, blank=True, null=True, db_column='categoria_id')
    prioridad = models.ForeignKey(Prioridad, on_delete=models.RESTRICT, db_column='prioridad_id')
    estado = models.ForeignKey(Estado, on_delete=models.RESTRICT, db_column='estado_id')

    class Meta:
        db_table = 'tickets'
        verbose_name = 'Ticket'
        verbose_name_plural = 'Tickets'

    def __str__(self):
        return f"#{self.id} - {self.titulo}"