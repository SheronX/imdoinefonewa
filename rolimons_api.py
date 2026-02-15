"""
Rolimons API Integration Module
Handles authentication, ad posting, and item sniping on Rolimons
"""

import aiohttp
import asyncio
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import json

# Browser headers for Rolimons API requests
BROWSER_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
    "Origin": "https://www.rolimons.com",
    "Referer": "https://www.rolimons.com/",
}


class RolimonsAPI:
    """Rolimons API client for ad posting and item sniping"""
    
    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
        self.cookies: Dict = {}
        self.user_id: Optional[str] = None
        self.username: Optional[str] = None
        self.is_authenticated = False
    
    async def init_session(self):
        """Initialize aiohttp session"""
        if not self.session:
            self.session = aiohttp.ClientSession()
    
    async def close_session(self):
        """Close aiohttp session"""
        if self.session:
            await self.session.close()
            self.session = None
    
    async def get_user_id(self, username: str) -> Optional[str]:
        """Get Roblox user ID from username"""
        try:
            await self.init_session()
            
            url = "https://users.roblox.com/v1/usernames/users"
            data = {"usernames": [username], "excludeBannedUsers": False}
            
            async with self.session.post(url, json=data, headers=BROWSER_HEADERS) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    if result.get("data"):
                        return str(result["data"][0]["id"])
            
            return None
        except Exception as e:
            print(f"Error getting user ID: {e}")
            return None
    
    async def get_rolimons_phrase(self, user_id: str) -> Optional[str]:
        """Get verification phrase from Rolimons"""
        try:
            await self.init_session()
            
            url = f"https://api.rolimons.com/auth/v1/getphrase/{user_id}"
            
            async with self.session.get(url, headers=BROWSER_HEADERS) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return data.get("phrase")
            
            return None
        except Exception as e:
            print(f"Error getting Rolimons phrase: {e}")
            return None
    
    async def verify_phrase_and_get_cookies(
        self, user_id: str, phrase: str
    ) -> Tuple[bool, Optional[Dict]]:
        """Verify phrase and get authentication cookies"""
        try:
            await self.init_session()
            
            url = "https://api.rolimons.com/auth/v1/verifyPhrase"
            data = {"userId": user_id, "phrase": phrase}
            
            async with self.session.post(
                url, json=data, headers=BROWSER_HEADERS
            ) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    if result.get("success"):
                        # Store cookies
                        self.cookies = dict(resp.cookies)
                        self.user_id = user_id
                        self.is_authenticated = True
                        return True, self.cookies
            
            return False, None
        except Exception as e:
            print(f"Error verifying phrase: {e}")
            return False, None
    
    async def post_ad(
        self,
        giving_items: List[Dict],
        receiving_items: List[Dict],
        title: str = "Trading",
    ) -> Tuple[bool, Optional[str]]:
        """Post an ad on Rolimons
        
        Args:
            giving_items: List of items to give (format: [{"id": "123", "count": 1}])
            receiving_items: List of items to receive (format: [{"id": "456", "count": 1}])
            title: Ad title
        
        Returns:
            Tuple of (success, ad_id or error_message)
        """
        if not self.is_authenticated:
            return False, "Not authenticated. Please login first."
        
        try:
            await self.init_session()
            
            url = "https://api.rolimons.com/trades/v1/createTrade"
            
            payload = {
                "title": title,
                "givingItems": giving_items,
                "receivingItems": receiving_items,
            }
            
            async with self.session.post(
                url,
                json=payload,
                headers=BROWSER_HEADERS,
                cookies=self.cookies,
            ) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    if result.get("success"):
                        ad_id = result.get("tradeId")
                        return True, ad_id
                    else:
                        return False, result.get("message", "Unknown error")
                else:
                    return False, f"HTTP {resp.status}"
        
        except Exception as e:
            print(f"Error posting ad: {e}")
            return False, str(e)
    
    async def get_active_ads(self) -> Tuple[bool, Optional[List[Dict]]]:
        """Get user's active ads"""
        if not self.is_authenticated:
            return False, None
        
        try:
            await self.init_session()
            
            url = f"https://api.rolimons.com/trades/v1/user/{self.user_id}/trades"
            
            async with self.session.get(
                url, headers=BROWSER_HEADERS, cookies=self.cookies
            ) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    if result.get("success"):
                        return True, result.get("data", [])
                    else:
                        return False, None
        
        except Exception as e:
            print(f"Error getting active ads: {e}")
            return False, None
        
        return False, None
    
    async def delete_ad(self, trade_id: str) -> Tuple[bool, Optional[str]]:
        """Delete an ad"""
        if not self.is_authenticated:
            return False, "Not authenticated"
        
        try:
            await self.init_session()
            
            url = f"https://api.rolimons.com/trades/v1/{trade_id}"
            
            async with self.session.delete(
                url, headers=BROWSER_HEADERS, cookies=self.cookies
            ) as resp:
                if resp.status == 200:
                    return True, trade_id
                else:
                    return False, f"HTTP {resp.status}"
        
        except Exception as e:
            print(f"Error deleting ad: {e}")
            return False, str(e)
    
    async def search_items(self, query: str) -> Tuple[bool, Optional[List[Dict]]]:
        """Search for items on Rolimons"""
        try:
            await self.init_session()
            
            url = "https://api.rolimons.com/items/v1/search"
            params = {"q": query, "limit": 10}
            
            async with self.session.get(
                url, params=params, headers=BROWSER_HEADERS
            ) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    if result.get("success"):
                        return True, result.get("data", [])
        
        except Exception as e:
            print(f"Error searching items: {e}")
        
        return False, None
    
    async def get_item_price(self, item_id: str) -> Tuple[bool, Optional[Dict]]:
        """Get current price of an item"""
        try:
            await self.init_session()
            
            url = f"https://api.rolimons.com/items/v1/{item_id}"
            
            async with self.session.get(url, headers=BROWSER_HEADERS) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    if result.get("success"):
                        return True, result.get("data")
        
        except Exception as e:
            print(f"Error getting item price: {e}")
        
        return False, None


class AdSniper:
    """Monitors and snipes good deals on Rolimons"""
    
    def __init__(self, rolimons_api: RolimonsAPI):
        self.api = rolimons_api
        self.is_sniping = False
        self.watched_items: Dict[str, Dict] = {}
        self.sniped_deals: List[Dict] = []
    
    def add_watched_item(
        self, item_id: str, min_price: float, max_price: float
    ):
        """Add an item to watch"""
        self.watched_items[item_id] = {
            "min_price": min_price,
            "max_price": max_price,
            "added_at": datetime.now().isoformat(),
        }
    
    def remove_watched_item(self, item_id: str):
        """Remove an item from watch list"""
        if item_id in self.watched_items:
            del self.watched_items[item_id]
    
    async def start_sniping(self, check_interval: int = 30):
        """Start sniping loop"""
        self.is_sniping = True
        
        while self.is_sniping:
            try:
                await self.check_deals()
                await asyncio.sleep(check_interval)
            except Exception as e:
                print(f"Error in sniping loop: {e}")
                await asyncio.sleep(check_interval)
    
    async def check_deals(self):
        """Check for good deals matching watched items"""
        for item_id, settings in self.watched_items.items():
            success, item_data = await self.api.get_item_price(item_id)
            
            if success and item_data:
                current_price = item_data.get("price", 0)
                
                if (
                    settings["min_price"]
                    <= current_price
                    <= settings["max_price"]
                ):
                    deal = {
                        "item_id": item_id,
                        "item_name": item_data.get("name"),
                        "price": current_price,
                        "found_at": datetime.now().isoformat(),
                    }
                    self.sniped_deals.append(deal)
    
    def stop_sniping(self):
        """Stop sniping loop"""
        self.is_sniping = False
    
    def get_sniped_deals(self, limit: int = 10) -> List[Dict]:
        """Get recently sniped deals"""
        return self.sniped_deals[-limit:]


# Global instances
rolimons_api = RolimonsAPI()
ad_sniper = AdSniper(rolimons_api)
