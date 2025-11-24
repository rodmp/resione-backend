from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from app.core.config import settings
from app.core.tenant import get_current_tenant

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


@event.listens_for(Session, "before_cursor_execute")
def set_search_path(db_conn, conn_record, *args, **kwargs):
    """Set search_path before each query to use tenant schema."""
    tenant_id = get_current_tenant()
    if tenant_id:
        # Obtener el schema_name del tenant
        # Por ahora usamos el schema 'public' y filtramos por condominium_id
        # En una implementación completa, cambiaríamos el search_path
        pass


def get_db():
    """Dependency to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

