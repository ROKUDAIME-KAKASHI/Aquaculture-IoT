import secrets
from web3 import Web3
import os

def create_wallet():
    print("Generating secure local Ethereum credentials...")
    # Use secrets to generate a random 32-byte private key
    priv = secrets.token_hex(32)
    private_key = "0x" + priv
    
    # Initialize Web3 (doesn't need provider just for local account operations)
    w3 = Web3()
    
    # Generate account from private key
    account = w3.eth.account.from_key(private_key)
    
    print("\n" + "="*50)
    print(" [*] NEW ETHEREUM WALLET GENERATED [*] ")
    print("="*50)
    print(f"[>] Public Address: {account.address}")
    print(f"[!] Private Key: {private_key}")
    print("="*50 + "\n")
    
    print("[WARNING]: Keep your private key secret! Never share it.")
    print("Since this is for a testnet, there is no real financial value, but it's good practice.\n")
    
    # Check if .env exists
    env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
    
    with open(env_path, "w") as f:
        f.write(f"ETH_ADDRESS={account.address}\n")
        f.write(f"ETH_PRIVATE_KEY={private_key}\n")
    print("[+] Successfully saved your credentials safely into a '.env' file!")
        
    print("\n[->] NEXT STEP:")
    print("1. Go to: https://sepoliafaucet.com/ (or any Sepolia Faucet)")
    print(f"2. Paste your Public Address: {account.address}")
    print("3. Claim your free Testnet ETH!\n")

if __name__ == "__main__":
    create_wallet()
