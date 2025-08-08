from datetime import datetime
import json
from sqlalchemy.ext.asyncio import AsyncSession
from ..models import AuditLog
from .kms import KeyManager

kms = KeyManager()


async def write_audit(db: AsyncSession, actor_id: int, action: str, target_id: str | None, details: dict) -> None:
    ts = datetime.utcnow().isoformat()
    payload = json.dumps({"actor_id": actor_id, "action": action, "target_id": target_id, "timestamp": ts, "details": details}, sort_keys=True)
    sig = kms.sign_text(payload)
    entry = AuditLog(
        actor_id=actor_id,
        action=action,
        target_id=target_id,
        details=details,
        signed_hash=sig["signature"],
        timestamp=datetime.fromisoformat(ts),
    )
    db.add(entry)
    await db.commit()