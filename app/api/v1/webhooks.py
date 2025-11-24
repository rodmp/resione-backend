from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.condominium import Condominium
from app.schemas.condominium import CondominiumCreate
from app.core.dependencies import require_role
from app.models.user import User
from app.services.tenant_service import create_condominium_with_schema
import os
import httpx
import json

router = APIRouter()

# Webhook token from environment
WEBHOOK_TOKEN = os.getenv("WEBHOOK_TOKEN", "change-me-in-production")
GITHUB_WEBHOOK_URL = os.getenv("GITHUB_WEBHOOK_URL", "")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")


def verify_webhook_token(authorization: str = Header(None)):
    """Verify webhook authorization token."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header"
        )
    
    token = authorization.replace("Bearer ", "")
    if token != WEBHOOK_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid webhook token"
        )
    return token


@router.post("/new-tenant")
async def create_new_tenant_webhook(
    condominium_data: CondominiumCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin"])),
    token: str = Depends(verify_webhook_token)
):
    """
    Webhook endpoint to create a new tenant.
    This triggers the CI/CD pipeline to create infrastructure.
    """
    try:
        # Create condominium in database
        condominium = create_condominium_with_schema(
            db=db,
            name=condominium_data.name,
            address=condominium_data.address
        )
        
        # Trigger GitHub Actions workflow
        if GITHUB_WEBHOOK_URL and GITHUB_TOKEN:
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        f"{GITHUB_WEBHOOK_URL}/repos/{os.getenv('GITHUB_REPO', 'owner/repo')}/actions/workflows/infrastructure-plan.yml/dispatches",
                        headers={
                            "Authorization": f"token {GITHUB_TOKEN}",
                            "Accept": "application/vnd.github.v3+json"
                        },
                        json={
                            "ref": "main",
                            "inputs": {
                                "tenant_id": condominium.id,
                                "tenant_name": condominium.name,
                                "tenant_address": condominium.address
                            }
                        }
                    )
                    response.raise_for_status()
            except Exception as e:
                # Log error but don't fail the request
                print(f"Error triggering GitHub workflow: {e}")
        
        return {
            "message": "Tenant created successfully",
            "tenant_id": condominium.id,
            "schema_name": condominium.schema_name,
            "status": "pending_infrastructure"
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating tenant: {str(e)}"
        )


@router.post("/tenant-ready")
async def tenant_ready_webhook(
    tenant_data: dict,
    db: Session = Depends(get_db),
    token: str = Depends(verify_webhook_token)
):
    """
    Webhook endpoint called by CI/CD when tenant infrastructure is ready.
    Updates the tenant status in the database.
    """
    tenant_id = tenant_data.get("tenant_id")
    status_value = tenant_data.get("status", "ready")
    
    if not tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing tenant_id"
        )
    
    condominium = db.query(Condominium).filter(Condominium.id == tenant_id).first()
    if not condominium:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    
    # Update tenant status (you might want to add a status field to Condominium model)
    # For now, we'll just mark it as active
    condominium.is_active = True
    db.commit()
    
    return {
        "message": "Tenant marked as ready",
        "tenant_id": tenant_id,
        "status": status_value
    }

