"""API v1 routers."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/status", tags=["Health"])
async def status():
    """API status endpoint."""
    return {"status": "ok", "message": "API is running"}


# Placeholder for future routers
# from app.api.v1 import auth, users, products, orders, payments
# router.include_router(auth.router, prefix="/auth", tags=["auth"])
# router.include_router(users.router, prefix="/users", tags=["users"])
# router.include_router(products.router, prefix="/products", tags=["products"])
# router.include_router(orders.router, prefix="/orders", tags=["orders"])
# router.include_router(payments.router, prefix="/payments", tags=["payments"])
