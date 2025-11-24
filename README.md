# Resione Backend API

Backend API para el sistema de administración de departamentos Resione, construido con FastAPI.

## 🚀 Tecnologías

- **FastAPI** - Framework web moderno y rápido
- **PostgreSQL** - Base de datos relacional
- **SQLAlchemy 2.0** - ORM para Python
- **Alembic** - Migraciones de base de datos
- **JWT** - Autenticación con tokens
- **Pydantic** - Validación de datos

## 📦 Instalación

```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# En Windows:
venv\Scripts\activate
# En Linux/Mac:
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

## ⚙️ Configuración

1. Crear archivo `.env` basado en `.env.example`:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/resione_db
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

2. Crear base de datos PostgreSQL:

```sql
CREATE DATABASE resione_db;
```

3. Ejecutar migraciones:

```bash
# Crear migración inicial
alembic revision --autogenerate -m "Initial migration"

# Aplicar migraciones
alembic upgrade head
```

## 🏃 Ejecutar

### Opción 1: Docker (Recomendado)

```bash
# Desarrollo
docker-compose up -d

# Producción
docker-compose -f docker-compose.prod.yml up -d
```

Ver [README.Docker.md](README.Docker.md) para más detalles.

### Opción 2: Local

```bash
# Modo desarrollo
uvicorn app.main:app --reload --port 8000

# Modo producción
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 📚 Documentación API

Una vez que el servidor esté corriendo, la documentación interactiva estará disponible en:

- **Swagger UI**: http://localhost:8000/api/v1/docs
- **ReDoc**: http://localhost:8000/api/v1/redoc

## 🏗 Estructura del Proyecto

```
backend/
├── app/
│   ├── api/
│   │   └── v1/          # Endpoints API v1
│   ├── core/             # Configuración y seguridad
│   ├── models/           # Modelos SQLAlchemy
│   ├── schemas/           # Schemas Pydantic
│   ├── services/          # Lógica de negocio (opcional)
│   ├── utils/             # Utilidades
│   ├── database.py        # Configuración DB
│   └── main.py            # Aplicación FastAPI
├── alembic/              # Migraciones
├── tests/                 # Tests
└── requirements.txt
```

## 🔐 Autenticación

El API utiliza JWT con refresh tokens:

1. **Login**: `POST /api/v1/auth/login`
   - Retorna `access_token` y `refresh_token`

2. **Refresh Token**: `POST /api/v1/auth/refresh`
   - Renueva el `access_token` usando el `refresh_token`

3. **Proteger endpoints**: Incluir header:
   ```
   Authorization: Bearer <access_token>
   ```

## 📋 Endpoints Principales

### Autenticación
- `POST /api/v1/auth/login` - Iniciar sesión
- `POST /api/v1/auth/refresh` - Renovar token
- `POST /api/v1/auth/register` - Registrar admin
- `GET /api/v1/auth/me` - Obtener usuario actual

### Departamentos
- `GET /api/v1/departments` - Listar departamentos
- `POST /api/v1/departments` - Crear departamento
- `GET /api/v1/departments/{id}` - Obtener departamento
- `PUT /api/v1/departments/{id}` - Actualizar departamento
- `DELETE /api/v1/departments/{id}` - Eliminar departamento

### Residentes
- `GET /api/v1/residents` - Listar residentes
- `POST /api/v1/residents` - Crear residente
- `GET /api/v1/residents/{id}` - Obtener residente
- `PUT /api/v1/residents/{id}` - Actualizar residente
- `DELETE /api/v1/residents/{id}` - Eliminar residente

### Pagos
- `GET /api/v1/payments` - Listar pagos
- `POST /api/v1/payments` - Crear pago
- `POST /api/v1/payments/{id}/validate` - Validar pago
- `POST /api/v1/payments/{id}/reject` - Rechazar pago

### Egresos
- `GET /api/v1/expenses` - Listar egresos
- `POST /api/v1/expenses` - Crear egreso
- `PUT /api/v1/expenses/{id}` - Actualizar egreso
- `DELETE /api/v1/expenses/{id}` - Eliminar egreso

### Notificaciones
- `GET /api/v1/notifications` - Listar notificaciones
- `POST /api/v1/notifications` - Crear notificación
- `POST /api/v1/notifications/{id}/send` - Enviar notificación

### Chat
- `GET /api/v1/chats` - Listar chats
- `GET /api/v1/chats/{id}/messages` - Obtener mensajes
- `POST /api/v1/chats/{id}/messages` - Enviar mensaje

### Mural
- `GET /api/v1/bulletins` - Listar comunicados
- `POST /api/v1/bulletins` - Crear comunicado
- `PUT /api/v1/bulletins/{id}` - Actualizar comunicado
- `DELETE /api/v1/bulletins/{id}` - Eliminar comunicado

## 🧪 Testing

```bash
# Ejecutar tests
pytest

# Con cobertura
pytest --cov=app
```

## 📝 Notas

- Los IDs se generan automáticamente usando UUID4
- Las fechas se manejan en UTC
- Los roles disponibles: `admin`, `subadmin`, `resident`, `tenant`
- Algunos endpoints requieren roles específicos

## 🚧 Próximos Pasos

1. Implementar subida de archivos a S3
2. Integrar Firebase Cloud Messaging para notificaciones push
3. Integrar Amazon SES para envío de correos
4. Agregar tests unitarios e integración
5. Implementar rate limiting
6. Agregar logging estructurado

