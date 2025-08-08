from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from ..models import AuditLog
from .kms import KeyManager

kms = KeyManager()


async def write_audit(db: AsyncSession, actor_id: int, action: str, target_id: str | None, details: dict) -> None:
    payload = f"{actor_id}|{action}|{target_id}|{datetime.utcnow().isoformat()}|{details}"  # simplistic
    sig = kms.sign_text(payload)
    entry = AuditLog(
        actor_id=actor_id,
        action=action,
        target_id=target_id,
        details=details,
        signed_hash=sig["signature"],
    )
    db.add(entry)
    await db.commit()