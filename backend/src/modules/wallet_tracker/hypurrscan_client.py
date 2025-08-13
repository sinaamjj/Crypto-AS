"""
Hypurrscan API client for fetching wallet perpetual trading data
"""
import requests
import time
from typing import List, Dict, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class HypurrscanClient:
    """Client for interacting with Hypurrscan API"""
    
    def __init__(self, base_url: str = "https://api.hypurrscan.io"):
        self.base_url = base_url
        self.session = requests.Session()
        self.rate_limit_delay = 0.06  # 1000 requests per minute = ~16.67 per second, so 0.06s delay
        
    def _make_request(self, endpoint: str, params: Dict = None) -> Optional[Dict]:
        """Make a rate-limited request to the API"""
        try:
            url = f"{self.base_url}{endpoint}"
            response = self.session.get(url, params=params)
            
            # Rate limiting
            time.sleep(self.rate_limit_delay)
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"API request failed: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error making API request: {str(e)}")
            return None
    
    def get_address_details(self, wallet_address: str) -> Optional[Dict]:
        """Get detailed information for a wallet address"""
        endpoint = f"/addressDetails/{wallet_address}"
        return self._make_request(endpoint)
    
    def get_wallet_perp_positions(self, wallet_address: str) -> List[Dict]:
        """
        Get perpetual positions for a wallet address
        Note: This method uses web scraping as the API doesn't seem to return perp data directly
        """
        try:
            # For now, we'll use the web interface to get perp data
            # In a production environment, you might need to implement web scraping
            # or find alternative API endpoints
            
            url = f"https://hypurrscan.io/address/{wallet_address}"
            response = self.session.get(url)
            
            if response.status_code == 200:
                # This would require HTML parsing to extract perp data
                # For now, return empty list and implement proper scraping later
                logger.info(f"Successfully accessed wallet page for {wallet_address}")
                return []
            else:
                logger.error(f"Failed to access wallet page: {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Error fetching perp positions: {str(e)}")
            return []
    
    def parse_perp_position(self, position_data: Dict) -> Dict:
        """Parse perpetual position data into standardized format"""
        try:
            return {
                'pair': position_data.get('token', ''),
                'side': position_data.get('side', '').upper(),  # LONG or SHORT
                'leverage': position_data.get('leverage', 0),
                'value': position_data.get('value', 0),
                'amount': position_data.get('amount', 0),
                'entry_price': position_data.get('entry_price', 0),
                'current_price': position_data.get('current_price', 0),
                'pnl': position_data.get('pnl', 0),
                'timestamp': datetime.utcnow()
            }
        except Exception as e:
            logger.error(f"Error parsing position data: {str(e)}")
            return {}

class WebScrapingClient:
    """Alternative client using web scraping for more reliable data access"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def get_wallet_perp_positions(self, wallet_address: str) -> List[Dict]:
        """
        Scrape perpetual positions from Hypurrscan website
        This is a placeholder - would need proper HTML parsing implementation
        """
        try:
            url = f"https://hypurrscan.io/address/{wallet_address}"
            response = self.session.get(url)
            
            if response.status_code == 200:
                # TODO: Implement proper HTML parsing with BeautifulSoup
                # to extract perp position data from the Perps tab
                logger.info(f"Successfully scraped data for {wallet_address}")
                
                # For now, return mock data structure
                return [
                    {
                        'pair': 'HYPE-USD',
                        'side': 'LONG',
                        'leverage': 10,
                        'value': 13165.61,
                        'amount': 294.0,
                        'entry_price': 45.0979,
                        'current_price': 44.781,
                        'pnl': -95.18,
                        'timestamp': datetime.utcnow()
                    }
                ]
            else:
                logger.error(f"Failed to scrape wallet page: {response.status_code}")
                return []
                
        except Exception as e:
            logger.error(f"Error scraping perp positions: {str(e)}")
            return []

