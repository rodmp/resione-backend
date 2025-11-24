from fastapi import APIRouter
from app.api.v1 import auth, condominiums, departments, residents, payments, expenses, notifications, chat, bulletin, webhooks

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(condominiums.router, prefix="/condominiums", tags=["condominiums"])
api_router.include_router(departments.router, prefix="/departments", tags=["departments"])
api_router.include_router(residents.router, prefix="/residents", tags=["residents"])
api_router.include_router(payments.router, prefix="/payments", tags=["payments"])
api_router.include_router(expenses.router, prefix="/expenses", tags=["expenses"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
api_router.include_router(chat.router, prefix="/chats", tags=["chat"])
api_router.include_router(bulletin.router, prefix="/bulletins", tags=["bulletin"])
api_router.include_router(webhooks.router, prefix="/webhook", tags=["webhooks"])

