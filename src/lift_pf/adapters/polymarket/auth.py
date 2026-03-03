from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(slots=True)
class PolymarketAuth:
    private_key: str = ""
    api_key: str = ""
    api_secret: str = ""
    api_passphrase: str = ""
    funder: str = ""
    signature_type: int = 0
    chain_id: int = 137

    @classmethod
    def from_env(cls) -> "PolymarketAuth":
        return cls(
            private_key=os.getenv("POLY_PRIVATE_KEY", ""),
            api_key=os.getenv("POLY_API_KEY", ""),
            api_secret=os.getenv("POLY_API_SECRET", ""),
            api_passphrase=os.getenv("POLY_API_PASSPHRASE", ""),
            funder=os.getenv("POLY_FUNDER", ""),
            signature_type=int(os.getenv("POLY_SIGNATURE_TYPE", "0")),
            chain_id=int(os.getenv("POLY_CHAIN_ID", "137")),
        )

    @property
    def has_l2_credentials(self) -> bool:
        return all([self.api_key, self.api_secret, self.api_passphrase])
