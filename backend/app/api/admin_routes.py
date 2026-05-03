from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import logging

from ..core.database import get_db
from ..core.security import get_current_user, require_role
from ..models.user import User, UserRole
from ..seeds.demo_seed import seed_demo_data, clear_demo_data

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/admin", tags=["admin"])

@router.post("/demo/seed")
async def demo_seed(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN)),
):
    """Seed the database with demo data for presentation."""
    summary = seed_demo_data(db)
    logger.info("Demo data seeded", extra={"user_id": current_user.id, "summary": summary})
    return {
        "status": "success",
        "message": "Demo data generated successfully",
        "summary": summary,
    }

@router.delete("/demo/clear")
async def demo_clear(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN)),
):
    """Remove only demo data from the database."""
    deleted = clear_demo_data(db)
    logger.info("Demo data cleared", extra={"user_id": current_user.id, "deleted": deleted})
    return {
        "status": "success",
        "message": "Demo data removed successfully",
        "deleted": deleted,
    }
