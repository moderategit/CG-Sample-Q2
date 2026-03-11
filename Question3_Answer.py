"""Question3.py
Demonstrates answers to the "General Blockchain" and "Exploring NFT" questions.
"""

from web3 import Web3
import os
import json
import requests
# PLACE IN UR API FOR ANKR RPC KEY
API_KEY = "XXXX-XXXXXXXX-XXXXXXXX-XXXXXXXX"

def get_web3():
    rpc = f"https://rpc.ankr.com/eth/{API_KEY}"
    if not rpc:
        raise RuntimeError("please set ETH_RPC_URL or INFURA_KEY environment variable")
    return Web3(Web3.HTTPProvider(rpc))

# ---------------------------------------------------------------------------
# Section 1: general blockchain questions
# ---------------------------------------------------------------------------

def general_blockchain():
    print("\n=== General blockchain questions ===\n")

    print("1. Can Bob use his Manhattan apartment as collateral on Compound?")
    print("Answer: no. Compound is a crypto lending protocol that only accepts on-chain")
    print("assets (ERC-20 tokens) as collateral. Real-world property cannot be")
    print("tokenized or enforced by the smart contracts, so Bob cannot directly")
    print("pledge his apartment. To use real estate one would need an on-chain")
    print("representation (a real-world asset token) recognized by the protocol, which")
    print("Compound does not support.")

    print("\n2. Impermanent loss in an ETH/USDC Uniswap v2 pool.")
    print("Initial state: 5 ETH + 5 000 USDC at 1 ETH=1000 USDC → pool value $10 000.")
    print("Later price: 1 ETH=1500 USDC. Arbitrageurs will rebalance the pool so that")
    print("the reserves satisfy x*y=k. Your LP position will now contain fewer ETH")
    print("and more USDC; the total USD value will be less than $10 000 (around")
    print("$9 132), demonstrating impermanent loss. The loss is 'impermanent'" )
    print("because if ETH returns to 1000 USDC you recover the original $10k. The")
    print("formula for your LP share is: new_ETH = sqrt(k/price), new_USDC = sqrt(k*price)." )

# ---------------------------------------------------------------------------
# Section 2: BAYC NFT exploration
# ---------------------------------------------------------------------------

def nft_exploration():
    print("\n=== BAYC NFT exploration ===\n")
    w3 = get_web3()
    bayc = w3.to_checksum_address("0xbc4ca0eda7647a8ab7c2061c2e118a18a936f13d")

    # minimal ERC-721 ABI subset
    abi = [
        {"constant":True, "inputs":[{"name":"tokenId","type":"uint256"}],
         "name":"tokenURI","outputs":[{"name":"","type":"string"}],
         "type":"function"},
        {"constant":True, "inputs":[], "name":"totalSupply",
         "outputs":[{"name":"","type":"uint256"}], "type":"function"},
        {"constant":True, "inputs":[{"name":"owner","type":"address"}],
         "name":"balanceOf","outputs":[{"name":"","type":"uint256"}],
         "type":"function"},
        {"constant":True, "inputs":[{"name":"tokenId","type":"uint256"}],
         "name":"ownerOf","outputs":[{"name":"","type":"address"}],
         "type":"function"}
    ]
    contract = w3.eth.contract(address=bayc, abi=abi)

    token_id = 3000
    uri = contract.functions.tokenURI(token_id).call()
    print("1. What is the metadata for NFT serial #3000 for BAYC? (Hint: The metadata is a json object explaining the attributes of the NFT)")
    print(f"Answer: Metadata URI for BAYC #{token_id}: {uri}")

    if uri.startswith("ipfs://"):
        url = uri.replace("ipfs://", "https://ipfs.io/ipfs/")
    else:
        url = uri
    print("Fetching JSON metadata from", url)
    resp = requests.get(url)
    metadata = resp.json()
    print("Metadata object:\n", json.dumps(metadata, indent=2))

    total = contract.functions.totalSupply().call()
    print("2. How many BAYC NFTs are minted in total?")
    print(f"\nAnswer: Total BAYC minted (totalSupply): {total}")

    addr = "0x49c73c9d361c04769a452e85d343b41ac38e0ee4"
    bal = contract.functions.balanceOf(w3.to_checksum_address(addr)).call()
    print("3. How many BAYC NFTs does the address 0x49c73c9d361c04769a452e85d343b41ac38e0ee4 own?")
    print(f"\nAnswer: Balance of {addr}: {bal} BAYC tokens")

    owner = contract.functions.ownerOf(token_id).call()
    print(f"4. Who is the owner of BAYC #{token_id}?")
    print(f"Answer: Owner of token {token_id}: {owner}")

    print("\n5. Is this metadata stored on IPFS or a Cloud Storage? What are the differences, pros and cons?")
    if "ipfs" in uri:
        print("The metadata is stored on IPFS (a decentralized content-addressed")
        print("network). IPFS ensures immutability and censorship resistance, but")
        print("require a gateway and may have availability issues if no node pins")
        print("the content. Cloud storage (e.g. HTTPS URL) is more reliable but")
        print("centralized and can be taken down or modified.")
    else:
        print("The metadata URL is not IPFS-based; likely cloud-hosted. That makes")
        print("it easier to serve but less decentralized and resilient to tampering.")

# ---------------------------------------------------------------------------
# main execution
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    general_blockchain()
    nft_exploration()
