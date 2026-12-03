# Sistema de Mesa de Ayuda TI (Help Desk)
**Asignatura:** Programación Back End — INACAP  
**Stack:** Python 3.14 · Django 6.1.3 · Django REST Framework · SimpleJWT · MariaDB (3FN) · Bootstrap 5

## Arquitectura y Funcionalidades
* **Arquitectura MVT:** Gestión de tickets de soporte con carga de evidencias, seguimiento temporal y base de conocimiento alineada con el **ODS 4 (Educación de Calidad)**.
* **Seguridad y RBAC:** Control de acceso basado en roles (Administrador, Soporte Técnico, Usuario), hashing PBKDF2, protección CSRF/XSS y consultas parametrizadas vía ORM.
* **API RESTful & JWT:** Endpoints CRUD completos (`/api/tickets/`, `/api/usuarios/`) protegidos mediante tokens Bearer (`/api/token/`).
* **Integración de API Externa:** Consumo en tiempo real de **Open Library Search API** (`/api/externa/recursos-ods4/`) para recomendar bibliografía de ciberseguridad.

## Despliegue Local
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mariadb -u root -p mesa_ayuda_db < mesa_ayuda_db.sql
python manage.py runserver
