import json
from pathlib import Path

import structlog

logger = structlog.get_logger()

ABI_PATH = Path(__file__).resolve().parents[2] / "blockchain" / "abi" / "ElectionVault.json"


class BlockchainService:
    """Lazy-initialised web3 bridge.  Falls back to a stub when Ganache / the
    provider is unreachable so the rest of the app can still run."""

    def __init__(self) -> None:
        self._w3 = None
        self._contract = None
        self._available = False

    def _ensure_connected(self) -> bool:
        if self._available:
            return True
        try:
            from eth_account import Account  # noqa: F401
            from web3 import Web3

            from config import settings

            self._w3 = Web3(Web3.HTTPProvider(settings.web3_provider_url))
            if not self._w3.is_connected():
                logger.warning("blockchain_unavailable", msg="Web3 provider not reachable – running in stub mode")
                return False

            abi = json.loads(ABI_PATH.read_text(encoding="utf-8")) if ABI_PATH.exists() else []
            if not abi:
                logger.warning("blockchain_no_abi", msg="No ABI found – running in stub mode")
                return False

            self._contract = self._w3.eth.contract(
                address=self._w3.to_checksum_address(settings.contract_address), abi=abi
            )
            self._available = True
            return True
        except Exception as exc:
            logger.warning("blockchain_init_failed", error=str(exc))
            return False

    async def cast_vote(self, election_id: str, vote_hash: str) -> str:
        if not self._ensure_connected():
            # Deterministic stub hash for dev/demo
            import hashlib

            stub = hashlib.sha256(f"{election_id}:{vote_hash}".encode()).hexdigest()
            return f"0x{stub}"

        from eth_account import Account

        from config import settings

        nonce = self._w3.eth.get_transaction_count(settings.admin_wallet_address)
        tx = self._contract.functions.castVote(election_id, vote_hash).build_transaction(
            {
                "chainId": settings.chain_id,
                "gas": 200000,
                "gasPrice": self._w3.eth.gas_price,
                "nonce": nonce,
            }
        )
        signed = Account.sign_transaction(tx, settings.admin_wallet_private_key)
        tx_hash = self._w3.eth.send_raw_transaction(signed.raw_transaction)
        receipt = self._w3.eth.wait_for_transaction_receipt(tx_hash)
        return receipt.transactionHash.hex()

    async def verify_vote_count(self, election_id: str) -> int:
        if not self._ensure_connected():
            from database import get_database

            db = get_database()
            return await db.votes.count_documents({"election_id": election_id})

        return int(self._contract.functions.getTotalVotes(election_id).call())

    async def get_vote_record(self, tx_hash: str) -> dict:
        if not self._ensure_connected():
            return {"tx_hash": tx_hash, "block": 0, "from": "stub", "to": "stub", "status": 1}

        tx = self._w3.eth.get_transaction(tx_hash)
        receipt = self._w3.eth.get_transaction_receipt(tx_hash)
        return {
            "tx_hash": tx_hash,
            "block": receipt.blockNumber,
            "from": tx["from"],
            "to": tx["to"],
            "status": receipt.status,
        }


blockchain_service = BlockchainService()
