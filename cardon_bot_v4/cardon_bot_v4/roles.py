from config import SUPER_ADMIN_ID, ROLE_ADMIN, ROLE_WORKER
from database import get_role

def is_super_admin(user_id: int) -> bool:
    return user_id == SUPER_ADMIN_ID

def is_admin(user_id: int) -> bool:
    if is_super_admin(user_id):
        return True
    return get_role(user_id) == ROLE_ADMIN

def is_worker(user_id: int) -> bool:
    if is_admin(user_id):
        return True
    return get_role(user_id) == ROLE_WORKER

def role_label(user_id: int) -> str:
    if is_super_admin(user_id):
        return "👑 Суперадмин"
    role = get_role(user_id)
    if role == ROLE_ADMIN:
        return "🛡 Админ"
    if role == ROLE_WORKER:
        return "🔧 Работник"
    return "👤 Клиент"
