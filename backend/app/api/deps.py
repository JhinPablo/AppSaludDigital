from fastapi import Depends, Header, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.security import Role, resolve_role_from_permission_key, validate_access_key
from app.db.session import get_db


def pagination_limit(limit: int = Query(default=10, ge=1, le=100)) -> int:
    return limit


def pagination_offset(offset: int = Query(default=0, ge=0)) -> int:
    return offset


def get_current_role(
    db: Session = Depends(get_db),
    _: str = Depends(validate_access_key),
    x_permission_key: str = Header(default="", alias="X-Permission-Key"),
) -> Role:
    return resolve_role_from_permission_key(db, x_permission_key)


def get_patient_scope_id(
    current_role: Role = Depends(get_current_role),
    x_patient_id: int | None = Header(default=None, alias="X-Patient-Id"),
) -> int | None:
    if current_role == Role.PACIENTE and x_patient_id is None:
        raise HTTPException(status_code=400, detail="X-Patient-Id is required for role paciente")
    return x_patient_id
