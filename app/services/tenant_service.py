from sqlalchemy import text
from sqlalchemy.orm import Session
from app.models.condominium import Condominium
from app.utils.id_generator import generate_id
import re


def create_schema_name(name: str) -> str:
    """Genera un nombre de schema válido para PostgreSQL."""
    # Convertir a minúsculas y reemplazar espacios/espacios especiales
    schema_name = re.sub(r'[^a-z0-9_]', '_', name.lower())
    # Limitar longitud y asegurar que empiece con letra
    schema_name = re.sub(r'^[^a-z]', 'c_', schema_name)
    schema_name = schema_name[:63]  # PostgreSQL limit
    return schema_name


def create_tenant_schema(db: Session, condominium_id: str, schema_name: str) -> bool:
    """Crea un nuevo schema en PostgreSQL para el tenant."""
    try:
        # Crear schema
        db.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{schema_name}"'))
        
        # Crear todas las tablas en el nuevo schema
        # Esto se hará mediante Alembic migrations específicas por tenant
        # Por ahora, solo creamos el schema
        
        db.commit()
        return True
    except Exception as e:
        db.rollback()
        print(f"Error creating schema: {e}")
        return False


def set_search_path(db: Session, schema_name: str) -> None:
    """Establece el search_path para las consultas SQL."""
    db.execute(text(f'SET search_path TO "{schema_name}", public'))


def create_condominium_with_schema(
    db: Session,
    name: str,
    address: str
) -> Condominium:
    """Crea un nuevo condominio y su schema correspondiente."""
    schema_name = create_schema_name(name)
    
    # Verificar que el schema_name sea único
    existing = db.query(Condominium).filter(
        Condominium.schema_name == schema_name
    ).first()
    
    if existing:
        # Si existe, agregar sufijo numérico
        counter = 1
        original_name = schema_name
        while existing:
            schema_name = f"{original_name}_{counter}"
            existing = db.query(Condominium).filter(
                Condominium.schema_name == schema_name
            ).first()
            counter += 1
    
    # Crear condominio
    condominium = Condominium(
        id=generate_id(),
        name=name,
        address=address,
        schema_name=schema_name,
        is_active=True
    )
    db.add(condominium)
    db.commit()
    db.refresh(condominium)
    
    # Crear schema en PostgreSQL
    if create_tenant_schema(db, condominium.id, schema_name):
        return condominium
    else:
        # Si falla la creación del schema, eliminar el condominio
        db.delete(condominium)
        db.commit()
        raise Exception("Failed to create tenant schema")

