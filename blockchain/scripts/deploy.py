import json
import os
from pathlib import Path

from solcx import compile_standard, install_solc
from web3 import Web3

BASE_DIR = Path(__file__).resolve().parents[1]
CONTRACT_PATH = BASE_DIR / "contracts" / "ElectionVault.sol"
ABI_OUT = BASE_DIR / "abi" / "ElectionVault.json"


def main() -> None:
    provider = os.getenv("WEB3_PROVIDER_URL", "http://localhost:8545")
    private_key = os.getenv("ADMIN_WALLET_PRIVATE_KEY", "")
    chain_id = int(os.getenv("CHAIN_ID", "1337"))

    if not private_key:
        raise RuntimeError("ADMIN_WALLET_PRIVATE_KEY is required")

    install_solc("0.8.19")

    source = CONTRACT_PATH.read_text(encoding="utf-8")
    compiled = compile_standard(
        {
            "language": "Solidity",
            "sources": {"ElectionVault.sol": {"content": source}},
            "settings": {
                "outputSelection": {"*": {"*": ["abi", "metadata", "evm.bytecode", "evm.sourceMap"]}}
            },
        },
        solc_version="0.8.19",
    )

    contract_data = compiled["contracts"]["ElectionVault.sol"]["ElectionVault"]
    abi = contract_data["abi"]
    bytecode = contract_data["evm"]["bytecode"]["object"]

    ABI_OUT.write_text(json.dumps(abi, indent=2), encoding="utf-8")

    w3 = Web3(Web3.HTTPProvider(provider))
    account = w3.eth.account.from_key(private_key)
    contract = w3.eth.contract(abi=abi, bytecode=bytecode)

    nonce = w3.eth.get_transaction_count(account.address)
    tx = contract.constructor().build_transaction(
        {
            "chainId": chain_id,
            "from": account.address,
            "nonce": nonce,
            "gas": 4_000_000,
            "gasPrice": w3.eth.gas_price,
        }
    )

    signed_tx = w3.eth.account.sign_transaction(tx, private_key=private_key)
    tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

    print("Contract deployed")
    print(f"Address: {receipt.contractAddress}")
    print(f"Tx hash: {receipt.transactionHash.hex()}")


if __name__ == "__main__":
    main()
