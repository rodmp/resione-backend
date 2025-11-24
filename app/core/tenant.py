from contextvars import ContextVar
from typing import Optional

# Context variable para almacenar el tenant_id actual
tenant_context: ContextVar[Optional[str]] = ContextVar('tenant_context', default=None)


def get_current_tenant() -> Optional[str]:
    """Obtener el tenant_id del contexto actual."""
    return tenant_context.get()


def set_current_tenant(tenant_id: str) -> None:
    """Establecer el tenant_id en el contexto actual."""
    tenant_context.set(tenant_id)

