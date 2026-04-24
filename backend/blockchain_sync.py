import os
import time
import sys
import requests
import json
from dotenv import load_dotenv

# Load credentials
current_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(current_dir, '..', '.env')
load_dotenv(env_path)

PINATA_JWT = os.getenv("PINATA_JWT")

if not PINATA_JWT:
    print("\n[X] Critical Error: PINATA_JWT not found in your .env file.")
    print("Please go to https://app.pinata.cloud, generate an API Key (JWT), and add it to your .env file like this:")
    print("PINATA_JWT=your_long_token_here")
    sys.exit(1)

def upload_to_ipfs():
    port = os.getenv("PORT", "8000")
    api_url = f"http://localhost:{port}/history"
    
    print(f"[-] Fetching sensor history from {api_url}...")
    try:
        res = requests.get(api_url)
        res.raise_for_status()
        json_data = res.json()
    except Exception as e:
        print(f"[X] Failed to fetch data from API: {e}")
        return
        
    if not json_data:
        print("[-] History is empty. Skipping upload.")
        return
        
    print("[>] Uploading to IPFS (Decentralized Web3 Storage)...")
    
    url = "https://api.pinata.cloud/pinning/pinJSONToIPFS"
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {PINATA_JWT}'
    }
    
    # Prepare payload for Pinata
    payload = {
        "pinataOptions": {
            "cidVersion": 1
        },
        "pinataMetadata": {
            "name": f"AquaConnect_Backup_{int(time.time())}",
        },
        "pinataContent": json_data
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        
        ipfs_hash = response.json()['IpfsHash']
        
        print("\n" + "="*60)
        print("[+] SUCCESS! Data permanently pinned to the IPFS Decentralized Network!")
        print(f"[LINK] View it Live: https://gateway.pinata.cloud/ipfs/{ipfs_hash}")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"[X] IPFS Upload failed: {e}")
        if 'response' in locals():
            print(f"Details: {response.text}")

if __name__ == "__main__":
    print("\n[*] Starting Autonomous Web3 Sync Agent [*]")
    print("Demo Configuration Active: Waiting 2 minutes (120 seconds) before uploading to IPFS.")
    print("Press Ctrl+C to stop it at any time.\n")
    
    while True:
        print("[ ] Sleeping for 2 minutes. Leave this script running...\n")
        time.sleep(120)
        upload_to_ipfs()
