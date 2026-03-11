require 'net/http'
require 'json'
require 'uri'

class CexData
  BINANCE_API = 'https://api.binance.com/api/v3'

  def initialize
  end

  # returns array of hashes: {base:, target:, market: 'binance'}
  def pairs
    uri = URI(BINANCE_API + '/exchangeInfo')
    res = Net::HTTP.get(uri)
    data = JSON.parse(res)
    data['symbols'].map do |s|
      {
        base: s['baseAsset'],
        target: s['quoteAsset'],
        market: 'binance'
      }
    end
  end

  # returns ticker hash for given pair
  def ticker(base, target)
    symbol = (base + target).upcase
    uri = URI(BINANCE_API + "/ticker/24hr?symbol=#{symbol}")
    res = Net::HTTP.get(uri)
    d = JSON.parse(res)
    {
      base: base.upcase,
      target: target.upcase,
      market: 'binance',
      bid: d['bidPrice'].to_f,
      ask: d['askPrice'].to_f,
      last: d['lastPrice'].to_f,
      volume: d['volume'].to_f
    }
  end

  # returns orderbook hash
  def orderbook(base, target)
    symbol = (base + target).upcase
    uri = URI(BINANCE_API + "/depth?symbol=#{symbol}&limit=100")
    res = Net::HTTP.get(uri)
    d = JSON.parse(res)
    {
      base: base.upcase,
      target: target.upcase,
      market: 'binance',
      asks: d['asks'].map { |price, qty| {price: price.to_f, amount: qty.to_f} },
      bids: d['bids'].map { |price, qty| {price: price.to_f, amount: qty.to_f} }
    }
  end
end

# if run as script, show sample outputs
if __FILE__ == $0
  c = CexData.new
  puts "pairs sample (first 5):"
  puts c.pairs.first(5).to_json

  puts "\nticker btc/usdt:"
  puts c.ticker('btc', 'usdt').to_json

  puts "\norderbook btc/usdt:"
  ob = c.orderbook('btc', 'usdt')
  puts "asks count: #{ob[:asks].size}, bids count: #{ob[:bids].size}"
  puts ob.to_json
end
