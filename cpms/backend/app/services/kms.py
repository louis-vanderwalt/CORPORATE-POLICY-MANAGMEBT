import hmac
import hashlib
import os
from typing import Dict


class KeyManager:
    def __init__(self) -> None:
        self.mode = os.getenv("KMS_MODE", "local")
        self.local_secret = os.getenv("LOCAL_SIGNING_SECRET", "dev-secret").encode()

    def sign_bytes(self, data: bytes) -> Dict[str, str]:
        if self.mode == "local":
            digest = hmac.new(self.local_secret, data, hashlib.sha256).hexdigest()
            return {"algorithm": "HMAC-SHA256", "signature": digest}
        # Stubs for AWS KMS / Azure Key Vault / HashiCorp Vault can be added here
        raise NotImplementedError("KMS mode not implemented")

    def sign_text(self, text: str) -> Dict[str, str]:
        return self.sign_bytes(text.encode())