import json
import os
from web3 import Web3
from solcx import compile_standard, install_solc
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- 1. CONFIGURATION ---
GANACHE_URL = os.getenv("GANACHE_URL", "http://127.0.0.1:7545")
MY_ADDRESS = os.getenv("MY_ADDRESS")
PRIVATE_KEY = os.getenv("PRIVATE_KEY")
CHAIN_ID = int(os.getenv("CHAIN_ID", 1337))

if not MY_ADDRESS or not PRIVATE_KEY:
    print("❌ ERROR: Missing MY_ADDRESS or PRIVATE_KEY in .env file.")
    exit()

print("⏳ Installing solc compiler (v0.8.0)...")
install_solc('0.8.0')

# --- 2. READ & COMPILE SMART CONTRACT ---
print("⚙️ Compiling HealthRecord.sol...")
try:
    with open("contracts/HealthRecord.sol", "r") as file:
        contract_source = file.read()
except FileNotFoundError:
    print("❌ ERROR: 'contracts/HealthRecord.sol' not found. Please ensure the file exists.")
    exit()

compiled_sol = compile_standard(
    {
        "language": "Solidity",
        "sources": {"HealthRecord.sol": {"content": contract_source}},
        "settings": {
            "outputSelection": {
                "*": {
                    "*":["abi", "metadata", "evm.bytecode", "evm.sourceMap"]
                }
            }
        },
    },
    solc_version="0.8.0",
)

# Extract Bytecode and ABI
bytecode = compiled_sol["contracts"]["HealthRecord.sol"]["HealthRecord"]["evm"]["bytecode"]["object"]
abi = compiled_sol["contracts"]["HealthRecord.sol"]["HealthRecord"]["abi"]

# --- 3. CONNECT TO GANACHE ---
print(f"🔗 Connecting to Blockchain at {GANACHE_URL}...")
w3 = Web3(Web3.HTTPProvider(GANACHE_URL))

if not w3.is_connected():
    print("❌ ERROR: Failed to connect to Ganache. Is Ganache running?")
    exit()

# --- 4. DEPLOY CONTRACT ---
print("🚀 Deploying Smart Contract...")
HealthRecord = w3.eth.contract(abi=abi, bytecode=bytecode)
nonce = w3.eth.get_transaction_count(MY_ADDRESS)

# Build the transaction
transaction = HealthRecord.constructor().build_transaction(
    {
        "chainId": CHAIN_ID,
        "gasPrice": w3.eth.gas_price,
        "from": MY_ADDRESS,
        "nonce": nonce,
    }
)

# Sign the transaction
signed_txn = w3.eth.account.sign_transaction(transaction, private_key=PRIVATE_KEY)

# Send the transaction
tx_hash = w3.eth.send_raw_transaction(signed_txn.raw_transaction)
print("⏳ Waiting for transaction to be mined...")

# Wait for the transaction receipt
tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

# ✅ ADD THIS PART
print("✅ Contract successfully deployed at address:", tx_receipt.contractAddress)

contract_data = {
    "address": tx_receipt.contractAddress,
    "abi": abi
}

with open("contract_data.json", "w") as f:
    json.dump(contract_data, f, indent=4)

print("💾 Contract data saved to 'contract_data.json'. You can now run app.py!")

