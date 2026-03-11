from web3 import Web3

# PLACE IN UR API FOR ANKR RPC KEY
API_KEY = "XXXX-XXXXXXXX-XXXXXXXX-XXXXXXXX"
# Connect to Polygon RPC
rpc_url = "https://rpc.ankr.com/polygon/{{API_KEY}}"
w3 = Web3(Web3.HTTPProvider(rpc_url))

# MANA contract address
mana_address = Web3.to_checksum_address(
    "0xa1c57f48f0deb89f569dfbe6e2b7f46d33606fd4"
)

# Minimal ERC20 ABI
erc20_abi = [
    {
        "constant": True,
        "inputs": [],
        "name": "totalSupply",
        "outputs": [{"name": "", "type": "uint256"}],
        "type": "function"
    }
]

# Create contract instance
contract = w3.eth.contract(address=mana_address, abi=erc20_abi)

# Call totalSupply
total_supply = contract.functions.totalSupply().call()

print("Raw Total Supply:", total_supply)

# Convert assuming 18 decimals
print("Total Supply (Human Readable):", total_supply / 10**18)