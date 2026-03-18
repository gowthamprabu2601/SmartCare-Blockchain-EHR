from flask import Flask, render_template, request, jsonify
from web3 import Web3
from cryptography.fernet import Fernet
from dotenv import load_dotenv
import json, hashlib, os

load_dotenv()
app = Flask(__name__)

# --- SECURE CONFIGURATION ---
GANACHE_URL = os.getenv("GANACHE_URL", "http://127.0.0.1:7545")
MY_ADDRESS = os.getenv("MY_ADDRESS")
PRIVATE_KEY = os.getenv("PRIVATE_KEY")
CHAIN_ID = int(os.getenv("CHAIN_ID", 1337))

w3 = Web3(Web3.HTTPProvider(GANACHE_URL))
try:
    with open("contract_data.json", "r") as f:
        c_data = json.load(f)
    contract = w3.eth.contract(address=c_data["address"], abi=c_data["abi"])
except FileNotFoundError:
    print("⚠️ Run deploy.py first!")

KEY_FILE = "secret.key"
if not os.path.exists(KEY_FILE):
    with open(KEY_FILE, "wb") as f: f.write(Fernet.generate_key())
with open(KEY_FILE, "rb") as f: cipher_suite = Fernet(f.read())

DB_FILE = "database.json"

def save_to_db(data):
    # 1. If file doesn't exist OR is completely empty (0 bytes), initialize it properly
    if not os.path.exists(DB_FILE) or os.stat(DB_FILE).st_size == 0:
        with open(DB_FILE, "w") as f: 
            json.dump({}, f)
            
    # 2. Try to read the file, but have a safety net if it's corrupted
    try:
        with open(DB_FILE, "r") as f: 
            db = json.load(f)
    except json.JSONDecodeError:
        db = {}  # Fallback to empty database if file is broken

    # 3. Update and save
    db.update(data)
    with open(DB_FILE, "w") as f: 
        json.dump(db, f, indent=4)
@app.route('/')
def home(): return render_template('index.html')

# BLOCKCHAIN: Save Health Analysis Data
@app.route('/api/health_record', methods=['POST'])
def add_health_record():
    data = request.json
    pid = data['patient_id']
    # Encrypt sensitive analysis data
    encrypted_data = cipher_suite.encrypt(json.dumps(data['analysis']).encode()).decode()
    
    # Generate Hash for Blockchain Integrity
    record_hash = hashlib.sha256(f"{pid}{json.dumps(data['analysis'])}".encode()).hexdigest()
    
    save_to_db({pid: {"name": data['name'], "encrypted_data": encrypted_data, "hash": record_hash}})
    
    # Send to Blockchain
    nonce = w3.eth.get_transaction_count(MY_ADDRESS)
    txn = contract.functions.addRecord(pid, record_hash).build_transaction({
        'chainId': CHAIN_ID, 'gasPrice': w3.eth.gas_price, 'from': MY_ADDRESS, 'nonce': nonce
    })
    signed_txn = w3.eth.account.sign_transaction(txn, private_key=PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(signed_txn.raw_transaction)
    
    return jsonify({"status": "success", "tx": w3.to_hex(tx_hash)})

# BLOCKCHAIN: Fetch & Decrypt Health Analysis
@app.route('/api/health_record/<pid>', methods=['GET'])
def get_health_record(pid):
    # 1. FIX: Check if database exists before trying to read it!
    if not os.path.exists(DB_FILE):
        return jsonify({"error": "Database is empty. No records exist yet."}), 404
        
    with open(DB_FILE, "r") as f: 
        db = json.load(f)
        
    if pid not in db: 
        return jsonify({"error": "Not found"}), 404
    
    record = db[pid]
    decrypted_data = json.loads(cipher_suite.decrypt(record['encrypted_data'].encode()).decode())
    
    # Verify with Blockchain automatically
    chain_hash = contract.functions.verifyRecord(pid).call()
    integrity = "Valid" if chain_hash == record['hash'] else "Tampered"

    return jsonify({"name": record['name'], "analysis": decrypted_data, "integrity": integrity, "hash": chain_hash})

if __name__ == '__main__':
    app.run(debug=True)