import csv
import json
import time
from datetime import datetime, timedelta
from flask import Flask, request, jsonify
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

app = Flask(__name__)

# Load CSV data
csv_data = []
with open('Question6.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        csv_data.append(row)

# GeckoTerminal API base
GT_BASE = 'https://api.geckoterminal.com/api/v2'

# Simple cache for prices: {address: {'price': float, 'timestamp': datetime}}
price_cache = {}
CACHE_TTL = timedelta(minutes=5)

# Rate limiter: simple counter
request_count = 0
last_reset = time.time()
RATE_LIMIT = 10  # requests per minute

def is_rate_limited():
    global request_count, last_reset
    now = time.time()
    if now - last_reset > 60:
        request_count = 0
        last_reset = now
    if request_count >= RATE_LIMIT:
        return True
    request_count += 1
    return False

def get_quote_price(network, quote_address):
    if quote_address in price_cache:
        cached = price_cache[quote_address]
        if datetime.now() - cached['timestamp'] < CACHE_TTL:
            return cached['price'], cached['timestamp']
    
    if is_rate_limited():
        raise Exception("Rate limited, try again later")
    
    url = f"{GT_BASE}/simple/networks/{network}/token_price/{quote_address}"
    resp = requests.get(url)
    if resp.status_code == 429:
        raise Exception("Rate limited by GeckoTerminal")
    resp.raise_for_status()
    data = resp.json()
    price = float(data['data']['attributes']['token_prices'][quote_address])
    timestamp = datetime.now()
    price_cache[quote_address] = {'price': price, 'timestamp': timestamp}
    return price, timestamp

def find_swap_csv(tx_hash, swap_log_index):
    for row in csv_data:
        if row['tx_hash'] == tx_hash and int(row['swap_log_index']) == swap_log_index:
            return row
    return None

def find_swap_live(network, pool_address, tx_hash):
    if is_rate_limited():
        raise Exception("Rate limited, try again later")
    
    url = f"{GT_BASE}/networks/{network}/pools/{pool_address}/trades"
    print(url)
    resp = requests.get(url)
    if resp.status_code == 429:
        raise Exception("Rate limited by GeckoTerminal")
    resp.raise_for_status()
    data = resp.json()
    for trade in data['data']:
        if trade['attributes']['tx_hash'] == tx_hash:
            # Convert to similar format
            return {
                'block_timestamp': trade['attributes']['block_timestamp'],
                'tx_hash': tx_hash,
                'from_token_amount': str(trade['attributes']['from_token_amount']),
                'to_token_amount': str(trade['attributes']['to_token_amount']),
                'from_token_address': trade['attributes']['from_token_address'],
                'to_token_address': trade['attributes']['to_token_address'],
                'pool_address': pool_address
            }
    return None

def compute_swap_price(swap, base_address):
    from_addr = swap['from_token_address']
    to_addr = swap['to_token_address']
    from_amt = float(swap['from_token_amount'])
    to_amt = float(swap['to_token_amount'])
    
    if from_addr == base_address:
        quote_addr = to_addr
        # Swapping base for quote: quote received / base sent = price
        swap_price_quote_in_base = to_amt / from_amt
    elif to_addr == base_address:
        quote_addr = from_addr
        # Swapping quote for base: quote sent / base received = price
        swap_price_quote_in_base = from_amt / to_amt
    else:
        raise ValueError("Base token not in swap")
    
    return quote_addr, swap_price_quote_in_base

@app.route('/swap-price/csv', methods=['GET'])
def swap_price_csv():
    try:
        network = request.args.get('network')
        base_token_address = request.args.get('base_token_address')
        tx_hash = request.args.get('tx_hash')
        swap_log_index_str = request.args.get('swap_log_index')
        
        if not all([network, base_token_address, tx_hash, swap_log_index_str]):
            return jsonify({'error': 'Missing required params'}), 400
        
        swap_log_index = int(swap_log_index_str)
        
        swap = find_swap_csv(tx_hash, swap_log_index)
        if not swap:
            return jsonify({'error': 'Swap not found'}), 404
        
        quote_addr, swap_price_quote_in_base = compute_swap_price(swap, base_token_address)
        
        quote_usd, observed_at = get_quote_price(network, quote_addr)
        base_usd = quote_usd / swap_price_quote_in_base
        
        response = {
            'data': {
                'network': network,
                'pool_address': swap['pool_address'],
                'tx_hash': tx_hash,
                'swap_log_index': swap_log_index,
                'block_timestamp': swap['block_timestamp'],
                'base_token_address': base_token_address,
                'quote_token_address': quote_addr,
                'swap_price_quote_in_base': str(swap_price_quote_in_base),
                'base_token_usd_price': str(base_usd),
                'quote_token_usd_price': str(quote_usd),
                'quote_token_price_source': f"{GT_BASE}/simple/networks/{network}/token_price/{quote_addr}",
                'quote_token_price_observed_at': observed_at.isoformat() + 'Z',
                'source': 'csv'
            }
        }
        return jsonify(response)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/swap-price/live', methods=['GET'])
def swap_price_live():
    try:
        network = request.args.get('network')
        base_token_address = request.args.get('base_token_address')
        tx_hash = request.args.get('tx_hash')
        pool_address = request.args.get('pool_address')

        if not all([network, base_token_address, tx_hash, pool_address]):
            return jsonify({'error': 'Missing required params'}), 400
        
        
        swap = find_swap_live(network, pool_address, tx_hash)
        if not swap:
            return jsonify({'error': 'Swap not found'}), 404
        
        quote_addr, swap_price_quote_in_base = compute_swap_price(swap, base_token_address)
        
        quote_usd, observed_at = get_quote_price(network, quote_addr)
        base_usd = quote_usd / swap_price_quote_in_base
        
        response = {
            'data': {
                'network': network,
                'pool_address': pool_address,
                'tx_hash': tx_hash,
                'block_timestamp': swap['block_timestamp'],
                'base_token_address': base_token_address,
                'quote_token_address': quote_addr,
                'swap_price_quote_in_base': str(swap_price_quote_in_base),
                'base_token_usd_price': str(base_usd),
                'quote_token_usd_price': str(quote_usd),
                'quote_token_price_source': f"{GT_BASE}/simple/networks/{network}/token_price/{quote_addr}",
                'quote_token_price_observed_at': observed_at.isoformat() + 'Z',
                'source': 'live'
            }
        }
        return jsonify(response)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)