# Docker Setup para Resione Backend

Guía para ejecutar el backend de Resione usando Docker y Docker Compose.

## 📋 Requisitos Previos

- Docker Desktop instalado (o Docker Engine + Docker Compose)
- Git (para clonar el repositorio)

## 🚀 Inicio Rápido

### Desarrollo

1. **Clonar el repositorio y navegar al directorio backend:**
   ```bash
   cd backend
   ```

2. **Crear archivo `.env` basado en `.env.docker`:**
   ```bash
   cp .env.docker .env
   ```

3. **Editar `.env` con tus configuraciones:**
   ```env
   POSTGRES_USER=resione_user
   POSTGRES_PASSWORD=tu_password_seguro
   POSTGRES_DB=resione_db
   SECRET_KEY=tu-secret-key-muy-seguro
   ```

4. **Iniciar los servicios:**
   ```bash
   docker-compose up -d
   ```

5. **Ver los logs:**
   ```bash
   docker-compose logs -f backend
   ```

6. **Acceder a la API:**
   - API: http://localhost:8000
   - Documentación Swagger: http://localhost:8000/api/v1/docs
   - ReDoc: http://localhost:8000/api/v1/redoc

### Producción

1. **Usar docker-compose.prod.yml:**
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

2. **O construir la imagen de producción:**
   ```bash
   docker build -f Dockerfile.prod -t resione-backend:latest .
   ```

## 🛠 Comandos Útiles

### Gestión de Contenedores

```bash
# Iniciar servicios
docker-compose up -d

# Detener servicios
docker-compose down

# Ver logs
docker-compose logs -f backend
docker-compose logs -f db

# Reiniciar un servicio
docker-compose restart backend

# Reconstruir imagen
docker-compose build --no-cache backend
```

### Base de Datos

```bash
# Ejecutar migraciones manualmente
docker-compose exec backend alembic upgrade head

# Crear nueva migración
docker-compose exec backend alembic revision --autogenerate -m "descripción"

# Acceder a PostgreSQL
docker-compose exec db psql -U resione_user -d resione_db

# Hacer backup de la base de datos
docker-compose exec db pg_dump -U resione_user resione_db > backup.sql

# Restaurar backup
docker-compose exec -T db psql -U resione_user resione_db < backup.sql
```

### Desarrollo

```bash
# Ejecutar comandos dentro del contenedor
docker-compose exec backend bash

# Ejecutar tests
docker-compose exec backend pytest

# Ver variables de entorno
docker-compose exec backend env
```

## 📁 Estructura de Volúmenes

- `postgres_data`: Datos persistentes de PostgreSQL
- `./app:/app/app`: Código de la aplicación (montado para desarrollo)
- `./alembic:/app/alembic`: Migraciones de Alembic

## 🔧 Configuración

### Variables de Entorno

Las variables de entorno se pueden configurar en:
1. Archivo `.env` (recomendado para desarrollo)
2. Variables de entorno del sistema
3. Docker Compose override files

### Puertos

- **8000**: API Backend
- **5432**: PostgreSQL

Para cambiar los puertos, edita `docker-compose.yml`:

```yaml
services:
  backend:
    ports:
      - "8001:8000"  # Cambiar 8001 al puerto deseado
  db:
    ports:
      - "5433:5432"  # Cambiar 5433 al puerto deseado
```

## 🐛 Troubleshooting

### El contenedor no inicia

1. Verificar logs:
   ```bash
   docker-compose logs backend
   ```

2. Verificar que el puerto no esté en uso:
   ```bash
   lsof -i :8000
   lsof -i :5432
   ```

3. Verificar permisos de archivos:
   ```bash
   chmod +x scripts/init-db.sh
   ```

### Error de conexión a la base de datos

1. Verificar que PostgreSQL esté corriendo:
   ```bash
   docker-compose ps
   ```

2. Verificar logs de la base de datos:
   ```bash
   docker-compose logs db
   ```

3. Verificar variables de entorno:
   ```bash
   docker-compose exec backend env | grep DATABASE
   ```

### Las migraciones no se ejecutan

1. Ejecutar manualmente:
   ```bash
   docker-compose exec backend alembic upgrade head
   ```

2. Verificar que el archivo `alembic.ini` esté configurado correctamente

## 🔒 Seguridad

### Producción

1. **Cambiar todas las contraseñas por defecto**
2. **Usar secretos seguros para SECRET_KEY**
3. **Configurar CORS apropiadamente**
4. **Usar HTTPS en producción**
5. **No exponer puertos de base de datos públicamente**

### Ejemplo de configuración segura:

```yaml
# docker-compose.prod.yml
services:
  db:
    ports: []  # No exponer puerto públicamente
  backend:
    environment:
      SECRET_KEY: ${SECRET_KEY}  # Desde secrets manager
```

## 📊 Monitoreo

### Health Checks

Los servicios incluyen health checks automáticos:

```bash
# Verificar estado
docker-compose ps

# Health check manual
curl http://localhost:8000/health
```

## 🚀 Despliegue

### Opciones de Despliegue

1. **Railway/Render**: Usar Dockerfile directamente
2. **AWS ECS**: Usar docker-compose.prod.yml
3. **GCP Cloud Run**: Usar Dockerfile.prod
4. **VPS**: Usar docker-compose.prod.yml

### Build y Push de Imagen

```bash
# Build
docker build -t resione-backend:latest .

# Tag para registro
docker tag resione-backend:latest registry.example.com/resione-backend:latest

# Push
docker push registry.example.com/resione-backend:latest
```

## 📝 Notas

- El contenedor de desarrollo incluye `--reload` para recarga automática
- El contenedor de producción usa múltiples workers para mejor rendimiento
- Los datos de PostgreSQL persisten en un volumen Docker
- Para desarrollo, el código se monta como volumen para cambios en tiempo real

