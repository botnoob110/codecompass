from fastapi import APIRouter

from auth import get_current_user
from services.user_service import list_users

router = APIRouter()


@router.get("/users")
def users():
    return list_users(get_current_user("demo"))
