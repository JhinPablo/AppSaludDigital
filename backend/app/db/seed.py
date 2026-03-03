from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_key
from app.models.api_key import PermissionKey


DEFAULT_PERMISSION_KEYS = {
    "admin-main": ("admin", settings.admin_permission_key),
    "medico-main": ("medico", settings.medico_permission_key),
    "paciente-main": ("paciente", settings.paciente_permission_key),
}


def seed_permission_keys(db: Session) -> None:
    for label, (role, raw_key) in DEFAULT_PERMISSION_KEYS.items():
        existing = db.execute(select(PermissionKey).where(PermissionKey.label == label)).scalar_one_or_none()
        digest = hash_key(raw_key)
        if existing:
            existing.role = role
            existing.key_hash = digest
            existing.is_active = True
            continue

        db.add(
            PermissionKey(
                label=label,
                role=role,
                key_hash=digest,
                is_active=True,
            )
        )

    db.commit()
