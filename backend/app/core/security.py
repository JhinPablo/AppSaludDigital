import hashlib
from enum import Enum

from fastapi import Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.api_key import PermissionKey


class Role(str, Enum):
    ADMIN = "admin"
    MEDICO = "medico"
    PACIENTE = "paciente"


def hash_key(raw_key: str) -> str:
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()


def validate_access_key(x_access_key: str = Header(default="", alias="X-Access-Key")) -> str:
    if not x_access_key or x_access_key not in settings.access_key_set:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid X-Access-Key",
        )
    return x_access_key


def resolve_role_from_permission_key(db: Session, permission_key: str) -> Role:
    if not permission_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-Permission-Key",
        )

    digest = hash_key(permission_key)
    stmt = select(PermissionKey).where(PermissionKey.key_hash == digest, PermissionKey.is_active.is_(True))
    permission = db.execute(stmt).scalar_one_or_none()
    if not permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid X-Permission-Key",
        )

    return Role(permission.role)


def enforce_role(current_role: Role, allowed_roles: set[Role]) -> None:
    if current_role not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Role '{current_role.value}' not allowed for this action",
        )
