"""
Telegram Bot Client for sending trading signals
"""
import requests
import logging
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class TelegramBotClient:
    """Client for sending messages via Telegram Bot API"""
    
    def __init__(self, bot_token: str = None):
        self.bot_token = bot_token
        self.base_url = "https://api.telegram.org/bot"
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json'
        })
    
    def set_bot_token(self, bot_token: str):
        """Set or update the bot token"""
        self.bot_token = bot_token
    
    def _make_request(self, method: str, data: Dict) -> Optional[Dict]:
        """Make a request to the Telegram Bot API"""
        if not self.bot_token:
            logger.error("Bot token not set")
            return None
        
        try:
            url = f"{self.base_url}{self.bot_token}/{method}"
            response = self.session.post(url, json=data)
            
            if response.status_code == 200:
                result = response.json()
                if result.get('ok'):
                    return result.get('result')
                else:
                    logger.error(f"Telegram API error: {result.get('description', 'Unknown error')}")
                    return None
            else:
                logger.error(f"HTTP error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Error making Telegram API request: {str(e)}")
            return None
    
    def send_message(self, chat_id: str, text: str, parse_mode: str = 'HTML', 
                    disable_notification: bool = False) -> bool:
        """
        Send a text message to a chat
        
        Args:
            chat_id: Unique identifier for the target chat or username (@channel)
            text: Text of the message to be sent (1-4096 characters)
            parse_mode: Mode for parsing entities ('HTML', 'Markdown', or None)
            disable_notification: Send message silently
        
        Returns:
            bool: True if message was sent successfully
        """
        data = {
            'chat_id': chat_id,
            'text': text,
            'disable_notification': disable_notification
        }
        
        if parse_mode:
            data['parse_mode'] = parse_mode
        
        result = self._make_request('sendMessage', data)
        if result:
            logger.info(f"Message sent to {chat_id}")
            return True
        else:
            logger.error(f"Failed to send message to {chat_id}")
            return False
    
    def get_chat_info(self, chat_id: str) -> Optional[Dict]:
        """Get information about a chat"""
        data = {'chat_id': chat_id}
        return self._make_request('getChat', data)
    
    def test_connection(self) -> bool:
        """Test if the bot token is valid"""
        result = self._make_request('getMe', {})
        if result:
            logger.info(f"Bot connected: {result.get('username', 'Unknown')}")
            return True
        else:
            logger.error("Failed to connect to Telegram Bot API")
            return False
    
    def format_signal_message(self, signal_data: Dict) -> str:
        """
        Format a trading signal into a Telegram message
        
        Args:
            signal_data: Dictionary containing signal information
        
        Returns:
            str: Formatted message text
        """
        try:
            pair = signal_data.get('pair', 'Unknown')
            signal_type = signal_data.get('signal_type', 'Unknown').upper()
            wallets = signal_data.get('wallets', [])
            wallet_count = len(wallets)
            stop_loss = signal_data.get('stop_loss', 0)
            targets = signal_data.get('targets', [])
            entry_price = signal_data.get('entry_price')
            timestamp = signal_data.get('timestamp', datetime.utcnow())
            
            # Format timestamp
            if isinstance(timestamp, str):
                timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            time_str = timestamp.strftime('%H:%M:%S UTC')
            
            # Create message
            message = f"🚨 <b>TRADING SIGNAL</b> 🚨\\n\\n"
            message += f"📊 <b>Pair:</b> {pair}\\n"
            message += f"📈 <b>Type:</b> {signal_type}\\n"
            message += f"👥 <b>Wallets:</b> {wallet_count} smart money wallets\\n"
            
            if entry_price:
                message += f"💰 <b>Entry Price:</b> ${entry_price:,.4f}\\n"
            
            message += f"🛑 <b>Stop Loss:</b> {stop_loss}%\\n"
            
            if targets:
                message += f"🎯 <b>Take Profits:</b>\\n"
                for i, tp in enumerate(targets, 1):
                    message += f"   TP{i}: {tp}%\\n"
            
            message += f"⏰ <b>Time:</b> {time_str}\\n\\n"
            
            # Add wallet addresses (first 3 for brevity)
            if wallets:
                message += f"🔍 <b>Smart Money Wallets:</b>\\n"
                for i, wallet in enumerate(wallets[:3], 1):
                    short_wallet = f"{wallet[:6]}...{wallet[-4:]}"
                    message += f"   {i}. <code>{short_wallet}</code>\\n"
                
                if len(wallets) > 3:
                    message += f"   ... and {len(wallets) - 3} more\\n"
            
            message += f"\\n⚠️ <i>Trade at your own risk. This is not financial advice.</i>"
            
            return message
            
        except Exception as e:
            logger.error(f"Error formatting signal message: {str(e)}")
            return f"🚨 Trading Signal Alert\\n\\nPair: {signal_data.get('pair', 'Unknown')}\\nType: {signal_data.get('signal_type', 'Unknown')}\\n\\nError formatting message details."
    
    def send_signal(self, chat_id: str, signal_data: Dict) -> bool:
        """
        Send a formatted trading signal to a chat
        
        Args:
            chat_id: Target chat ID or username
            signal_data: Signal information dictionary
        
        Returns:
            bool: True if signal was sent successfully
        """
        try:
            message = self.format_signal_message(signal_data)
            return self.send_message(chat_id, message, parse_mode='HTML')
        except Exception as e:
            logger.error(f"Error sending signal: {str(e)}")
            return False
    
    def send_performance_update(self, chat_id: str, signal_data: Dict, 
                               outcome: str, hit_price: float, pnl_percent: float) -> bool:
        """
        Send a performance update when a signal hits SL or TP
        
        Args:
            chat_id: Target chat ID or username
            signal_data: Original signal information
            outcome: 'SL_HIT', 'TP1_HIT', 'TP2_HIT', etc.
            hit_price: Price at which the level was hit
            pnl_percent: Profit/Loss percentage
        
        Returns:
            bool: True if update was sent successfully
        """
        try:
            pair = signal_data.get('pair', 'Unknown')
            signal_type = signal_data.get('signal_type', 'Unknown').upper()
            entry_price = signal_data.get('entry_price', 0)
            
            # Determine emoji and status text
            if outcome == 'SL_HIT':
                emoji = "🔴"
                status = "STOP LOSS HIT"
                color = "red"
            elif 'TP' in outcome:
                emoji = "🟢"
                tp_num = outcome.replace('_HIT', '').replace('TP', '')
                status = f"TAKE PROFIT {tp_num} HIT"
                color = "green"
            else:
                emoji = "🔵"
                status = outcome.replace('_', ' ')
                color = "blue"
            
            # Format PnL
            pnl_sign = "+" if pnl_percent > 0 else ""
            pnl_color = "🟢" if pnl_percent > 0 else "🔴"
            
            message = f"{emoji} <b>{status}</b> {emoji}\\n\\n"
            message += f"📊 <b>Pair:</b> {pair}\\n"
            message += f"📈 <b>Type:</b> {signal_type}\\n"
            message += f"💰 <b>Entry:</b> ${entry_price:,.4f}\\n"
            message += f"🎯 <b>Hit Price:</b> ${hit_price:,.4f}\\n"
            message += f"{pnl_color} <b>PnL:</b> {pnl_sign}{pnl_percent:.2f}%\\n\\n"
            message += f"⏰ <b>Time:</b> {datetime.utcnow().strftime('%H:%M:%S UTC')}"
            
            return self.send_message(chat_id, message, parse_mode='HTML')
            
        except Exception as e:
            logger.error(f"Error sending performance update: {str(e)}")
            return False
    
    def send_daily_summary(self, chat_id: str, summary_data: Dict) -> bool:
        """
        Send a daily performance summary
        
        Args:
            chat_id: Target chat ID or username
            summary_data: Performance summary data
        
        Returns:
            bool: True if summary was sent successfully
        """
        try:
            total_signals = summary_data.get('total_signals', 0)
            profitable_signals = summary_data.get('profitable_signals', 0)
            win_rate = summary_data.get('win_rate', 0)
            total_pnl = summary_data.get('total_pnl_percent', 0)
            avg_pnl = summary_data.get('average_pnl_percent', 0)
            
            message = f"📊 <b>DAILY PERFORMANCE SUMMARY</b> 📊\\n\\n"
            message += f"📈 <b>Total Signals:</b> {total_signals}\\n"
            message += f"✅ <b>Profitable:</b> {profitable_signals}\\n"
            message += f"🎯 <b>Win Rate:</b> {win_rate:.1f}%\\n"
            message += f"💰 <b>Total PnL:</b> {total_pnl:+.2f}%\\n"
            message += f"📊 <b>Average PnL:</b> {avg_pnl:+.2f}%\\n\\n"
            
            # Add outcome breakdown if available
            outcome_counts = summary_data.get('outcome_breakdown', {}).get('counts', {})
            if outcome_counts:
                message += f"📋 <b>Breakdown:</b>\\n"
                for outcome, count in outcome_counts.items():
                    if outcome == 'SL_HIT':
                        message += f"   🔴 Stop Loss: {count}\\n"
                    elif 'TP' in outcome:
                        tp_num = outcome.replace('_HIT', '').replace('TP', '')
                        message += f"   🟢 TP{tp_num}: {count}\\n"
            
            message += f"\\n📅 <b>Date:</b> {datetime.utcnow().strftime('%Y-%m-%d')}"
            
            return self.send_message(chat_id, message, parse_mode='HTML')
            
        except Exception as e:
            logger.error(f"Error sending daily summary: {str(e)}")
            return False

