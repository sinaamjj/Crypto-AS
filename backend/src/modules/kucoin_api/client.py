"""
KuCoin API Client for price data and signal performance tracking
"""
import requests
import time
import logging
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class KuCoinClient:
    """Client for interacting with KuCoin public API"""
    
    def __init__(self, base_url: str = "https://api.kucoin.com"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'TradingSignalSystem/1.0'
        })
        
        # Rate limiting - KuCoin allows different weights per endpoint
        self.rate_limit_delay = 0.1  # Conservative delay between requests
        
    def _make_request(self, endpoint: str, params: Dict = None) -> Optional[Dict]:
        """Make a rate-limited request to the KuCoin API"""
        try:
            url = f"{self.base_url}{endpoint}"
            response = self.session.get(url, params=params)
            
            # Rate limiting
            time.sleep(self.rate_limit_delay)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('code') == '200000':  # KuCoin success code
                    return data.get('data')
                else:
                    logger.error(f"KuCoin API error: {data.get('msg', 'Unknown error')}")
                    return None
            else:
                logger.error(f"HTTP error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error making API request: {str(e)}")
            return None
    
    def get_ticker(self, symbol: str) -> Optional[Dict]:
        """Get ticker data for a specific symbol"""
        endpoint = "/api/v1/market/orderbook/level1"
        params = {'symbol': symbol}
        
        data = self._make_request(endpoint, params)
        if data:
            return {
                'symbol': symbol,
                'price': float(data.get('price', 0)),
                'best_bid': float(data.get('bestBid', 0)),
                'best_ask': float(data.get('bestAsk', 0)),
                'timestamp': int(data.get('time', 0)),
                'datetime': datetime.fromtimestamp(int(data.get('time', 0)) / 1000)
            }
        return None
    
    def get_all_tickers(self) -> List[Dict]:
        """Get ticker data for all symbols"""
        endpoint = "/api/v1/market/allTickers"
        
        data = self._make_request(endpoint)
        if data and 'ticker' in data:
            tickers = []
            for ticker in data['ticker']:
                try:
                    tickers.append({
                        'symbol': ticker.get('symbol'),
                        'price': float(ticker.get('last', 0)),
                        'best_bid': float(ticker.get('sell', 0)),  # Note: KuCoin uses 'sell' for best bid
                        'best_ask': float(ticker.get('buy', 0)),   # Note: KuCoin uses 'buy' for best ask
                        'change_rate': float(ticker.get('changeRate', 0)),
                        'volume': float(ticker.get('vol', 0)),
                        'high_24h': float(ticker.get('high', 0)),
                        'low_24h': float(ticker.get('low', 0)),
                        'timestamp': int(data.get('time', 0)),
                        'datetime': datetime.fromtimestamp(int(data.get('time', 0)) / 1000)
                    })
                except (ValueError, TypeError) as e:
                    logger.warning(f"Error parsing ticker data for {ticker.get('symbol')}: {str(e)}")
                    continue
            
            return tickers
        return []
    
    def get_price(self, symbol: str) -> Optional[float]:
        """Get current price for a symbol"""
        ticker = self.get_ticker(symbol)
        return ticker['price'] if ticker else None
    
    def get_multiple_prices(self, symbols: List[str]) -> Dict[str, float]:
        """Get current prices for multiple symbols efficiently"""
        # For small number of symbols, use individual requests
        if len(symbols) <= 5:
            prices = {}
            for symbol in symbols:
                price = self.get_price(symbol)
                if price is not None:
                    prices[symbol] = price
            return prices
        
        # For larger number of symbols, use all tickers endpoint
        all_tickers = self.get_all_tickers()
        prices = {}
        
        for ticker in all_tickers:
            if ticker['symbol'] in symbols:
                prices[ticker['symbol']] = ticker['price']
        
        return prices
    
    def convert_hypurrscan_pair_to_kucoin(self, pair: str) -> str:
        """
        Convert Hypurrscan pair format to KuCoin format
        Examples:
        - "ETH/USDT" -> "ETH-USDT"
        - "BTC/USDT" -> "BTC-USDT"
        - "HYPE-USD" -> "HYPE-USDT" (assuming USD means USDT)
        """
        if '/' in pair:
            base, quote = pair.split('/')
            return f"{base}-{quote}"
        elif '-' in pair:
            base, quote = pair.split('-')
            # Convert USD to USDT for KuCoin
            if quote == 'USD':
                quote = 'USDT'
            return f"{base}-{quote}"
        else:
            # Assume it's already in correct format or needs USDT
            return f"{pair}-USDT"
    
    def check_symbol_exists(self, symbol: str) -> bool:
        """Check if a trading symbol exists on KuCoin"""
        ticker = self.get_ticker(symbol)
        return ticker is not None
    
    def get_symbols_list(self) -> List[str]:
        """Get list of all available trading symbols"""
        endpoint = "/api/v1/symbols"
        
        data = self._make_request(endpoint)
        if data:
            return [item.get('symbol') for item in data if item.get('symbol')]
        return []
    
    def calculate_price_change_percentage(self, entry_price: float, current_price: float) -> float:
        """Calculate percentage change from entry price to current price"""
        if entry_price == 0:
            return 0.0
        return ((current_price - entry_price) / entry_price) * 100
    
    def check_stop_loss_hit(self, entry_price: float, current_price: float, 
                           sl_percentage: float, position_type: str) -> bool:
        """
        Check if stop loss has been hit
        sl_percentage should be negative (e.g., -2.5 for 2.5% stop loss)
        """
        price_change = self.calculate_price_change_percentage(entry_price, current_price)
        
        if position_type.upper() == 'LONG':
            return price_change <= sl_percentage
        elif position_type.upper() == 'SHORT':
            return price_change >= abs(sl_percentage)  # For shorts, positive change is bad
        
        return False
    
    def check_take_profit_hit(self, entry_price: float, current_price: float, 
                             tp_percentage: float, position_type: str) -> bool:
        """
        Check if take profit has been hit
        tp_percentage should be positive (e.g., 2.0 for 2% take profit)
        """
        price_change = self.calculate_price_change_percentage(entry_price, current_price)
        
        if position_type.upper() == 'LONG':
            return price_change >= tp_percentage
        elif position_type.upper() == 'SHORT':
            return price_change <= -tp_percentage  # For shorts, negative change is good
        
        return False
    
    def get_market_data_summary(self, symbols: List[str] = None) -> Dict:
        """Get a summary of market data for specified symbols or all symbols"""
        if symbols:
            prices = self.get_multiple_prices(symbols)
            return {
                'symbols_count': len(symbols),
                'prices_retrieved': len(prices),
                'symbols': list(prices.keys()),
                'timestamp': datetime.utcnow().isoformat()
            }
        else:
            all_tickers = self.get_all_tickers()
            return {
                'total_symbols': len(all_tickers),
                'timestamp': all_tickers[0]['datetime'].isoformat() if all_tickers else None,
                'sample_symbols': [t['symbol'] for t in all_tickers[:10]]
            }

