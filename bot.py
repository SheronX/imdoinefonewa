import os
import asyncio
import json
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path

import discord
from discord.ext import commands
from dotenv import load_dotenv

from rolimons_api import rolimons_api, ad_sniper

# Load environment variables
load_dotenv()

# Configuration
DISCORD_BOT_TOKEN = os.getenv("DISCORD_BOT_TOKEN", "")
COMMAND_PREFIX = os.getenv("COMMAND_PREFIX", "!")
DATA_DIR = Path(__file__).parent / "data"
DATA_FILE = DATA_DIR / "bot_data.json"
ROLIMONS_DATA_FILE = DATA_DIR / "rolimons_data.json"

# Ensure data directory exists
DATA_DIR.mkdir(exist_ok=True)


class BotData:
    """Handles bot data storage and retrieval"""
    
    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.data: Dict = {}
        self.load()
    
    def load(self):
        """Load data from JSON file"""
        if self.file_path.exists():
            try:
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
            except Exception as e:
                print(f"Error loading data: {e}")
                self.data = {}
        else:
            self.data = {
                "commands_used": 0,
                "messages_seen": 0,
                "servers": [],
                "logs": []
            }
            self.save()
    
    def save(self):
        """Save data to JSON file"""
        try:
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving data: {e}")
    
    def increment_commands(self):
        """Increment command counter"""
        self.data["commands_used"] = self.data.get("commands_used", 0) + 1
        self.save()
    
    def increment_messages(self):
        """Increment message counter"""
        self.data["messages_seen"] = self.data.get("messages_seen", 0) + 1
        self.save()
    
    def add_log(self, message: str):
        """Add a log entry"""
        logs = self.data.get("logs", [])
        logs.append({
            "timestamp": datetime.now().isoformat(),
            "message": message
        })
        # Keep only last 100 logs
        self.data["logs"] = logs[-100:]
        self.save()
    
    def update_servers(self, guilds: List):
        """Update server list"""
        self.data["servers"] = [
            {
                "id": str(guild.id),
                "name": guild.name,
                "member_count": guild.member_count
            }
            for guild in guilds
        ]
        self.save()


class RolimonsData:
    """Handles Rolimons-specific data"""
    
    def __init__(self, file_path: Path):
        self.file_path = file_path
        self.data: Dict = {}
        self.load()
    
    def load(self):
        """Load Rolimons data"""
        if self.file_path.exists():
            try:
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
            except Exception as e:
                print(f"Error loading Rolimons data: {e}")
                self.data = {}
        else:
            self.data = {
                "user_accounts": {},
                "active_ads": [],
                "watched_items": {},
                "sniped_deals": []
            }
            self.save()
    
    def save(self):
        """Save Rolimons data"""
        try:
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving Rolimons data: {e}")
    
    def add_account(self, user_id: str, username: str, cookies: Dict):
        """Store authenticated account"""
        self.data["user_accounts"][user_id] = {
            "username": username,
            "cookies": cookies,
            "added_at": datetime.now().isoformat()
        }
        self.save()
    
    def get_account(self, user_id: str) -> Optional[Dict]:
        """Get stored account"""
        return self.data["user_accounts"].get(user_id)


class DiscordBot(commands.Bot):
    """Custom Discord bot class with Rolimons features (English Version)"""
    
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.guilds = True
        intents.members = True
        
        super().__init__(
            command_prefix=COMMAND_PREFIX,
            intents=intents,
            help_command=commands.DefaultHelpCommand()
        )
        
        self.bot_data = BotData(DATA_FILE)
        self.rolimons_data = RolimonsData(ROLIMONS_DATA_FILE)
        self.start_time = datetime.now()
    
    async def setup_hook(self):
        """Called when the bot is starting up"""
        print(f"Bot is setting up...")
        await self.load_commands()
    
    async def load_commands(self):
        """Load bot commands"""
        
        # ============================================================
        # Basic Commands
        # ============================================================
        
        @self.command(name="ping")
        async def ping(ctx):
            """Check bot latency"""
            self.bot_data.increment_commands()
            latency = round(self.latency * 1000)
            await ctx.send(f"🏓 Pong! Latency: {latency}ms")
            self.bot_data.add_log(f"Ping command used by {ctx.author}")
        
        @self.command(name="stats")
        async def stats(ctx):
            """Show bot statistics"""
            self.bot_data.increment_commands()
            
            uptime = datetime.now() - self.start_time
            hours, remainder = divmod(int(uptime.total_seconds()), 3600)
            minutes, seconds = divmod(remainder, 60)
            
            embed = discord.Embed(
                title="📊 Bot Statistics",
                color=discord.Color.blue(),
                timestamp=datetime.now()
            )
            embed.add_field(name="Servers", value=len(self.guilds), inline=True)
            embed.add_field(name="Users", value=sum(g.member_count for g in self.guilds), inline=True)
            embed.add_field(name="Uptime", value=f"{hours}h {minutes}m {seconds}s", inline=True)
            embed.add_field(name="Commands Used", value=self.bot_data.data.get("commands_used", 0), inline=True)
            embed.add_field(name="Messages Seen", value=self.bot_data.data.get("messages_seen", 0), inline=True)
            embed.add_field(name="Latency", value=f"{round(self.latency * 1000)}ms", inline=True)
            
            await ctx.send(embed=embed)
            self.bot_data.add_log(f"Stats command used by {ctx.author}")
        
        @self.command(name="info")
        async def info(ctx):
            """Show bot information"""
            self.bot_data.increment_commands()
            
            embed = discord.Embed(
                title="ℹ️ Bot Information",
                description="Discord bot with Rolimons integration",
                color=discord.Color.green()
            )
            embed.add_field(name="Prefix", value=COMMAND_PREFIX, inline=True)
            embed.add_field(name="Discord.py", value=discord.__version__, inline=True)
            embed.add_field(name="Commands", value=f"Use `{COMMAND_PREFIX}help` to see all commands", inline=False)
            
            await ctx.send(embed=embed)
            self.bot_data.add_log(f"Info command used by {ctx.author}")

        @self.command(name="hello")
        async def hello(ctx):
            """Say hello"""
            self.bot_data.increment_commands()
            await ctx.send(f"👋 Hello {ctx.author.mention}!")
            self.bot_data.add_log(f"Hello command used by {ctx.author}")
        
        # ============================================================
        # Rolimons Commands
        # ============================================================
        
        @self.command(name="login")
        async def rolimons_login(ctx, username: str):
            """Login to Rolimons account
            
            Usage: !login your_username
            """
            self.bot_data.increment_commands()
            
            try:
                await ctx.send(f"🔐 Logging in to Rolimons as `{username}`...")
                
                # Get user ID
                user_id = await rolimons_api.get_user_id(username)
                if not user_id:
                    await ctx.send(f"❌ User `{username}` not found on Roblox.")
                    return
                
                # Get verification phrase
                phrase = await rolimons_api.get_rolimons_phrase(user_id)
                if not phrase:
                    await ctx.send("❌ Failed to get verification phrase from Rolimons.")
                    return
                
                await ctx.send(f"📝 Verification phrase: `{phrase}`\n\n**Steps:**\n1. Go to https://www.rolimons.com\n2. Click on your profile\n3. Go to Settings\n4. Paste this phrase in the verification field\n5. Once verified, use `!verify {user_id}`")
                
                self.bot_data.add_log(f"Rolimons login started by {ctx.author} for {username}")
            
            except Exception as e:
                await ctx.send(f"❌ Error: {str(e)}")
                self.bot_data.add_log(f"Rolimons login error: {str(e)}")
        
        @self.command(name="verify")
        async def rolimons_verify(ctx, user_id: str):
            """Verify Rolimons account after entering phrase
            
            Usage: !verify user_id
            """
            self.bot_data.increment_commands()
            
            try:
                await ctx.send("⏳ Verifying account...")
                
                # Get phrase again to verify
                phrase = await rolimons_api.get_rolimons_phrase(user_id)
                if not phrase:
                    await ctx.send("❌ Verification failed. Please try again.")
                    return
                
                success, cookies = await rolimons_api.verify_phrase_and_get_cookies(user_id, phrase)
                
                if success:
                    # Store account
                    self.rolimons_data.add_account(str(ctx.author.id), user_id, cookies)
                    await ctx.send("✅ Successfully authenticated with Rolimons!")
                    self.bot_data.add_log(f"Rolimons account verified for {ctx.author}")
                else:
                    await ctx.send("❌ Verification failed. Make sure you entered the phrase correctly.")
            
            except Exception as e:
                await ctx.send(f"❌ Error: {str(e)}")
        
        @self.command(name="post_ad")
        async def post_ad(ctx, *, ad_details: str):
            """Post an ad on Rolimons
            
            Usage: !post_ad giving:item1,item2 receiving:item3,item4
            """
            self.bot_data.increment_commands()
            
            try:
                if not rolimons_api.is_authenticated:
                    await ctx.send("❌ Not authenticated. Use `!login` first.")
                    return
                
                # Parse ad details (simple format)
                parts = ad_details.split(" ")
                giving = []
                receiving = []
                
                for part in parts:
                    if part.startswith("giving:"):
                        items = part.replace("giving:", "").split(",")
                        giving = [{"id": item.strip(), "count": 1} for item in items]
                    elif part.startswith("receiving:"):
                        items = part.replace("receiving:", "").split(",")
                        receiving = [{"id": item.strip(), "count": 1} for item in items]
                
                if not giving or not receiving:
                    await ctx.send("❌ Invalid format. Use: `!post_ad giving:item1 receiving:item2`")
                    return
                
                success, result = await rolimons_api.post_ad(giving, receiving)
                
                if success:
                    await ctx.send(f"✅ Ad posted successfully! Ad ID: `{result}`")
                    self.bot_data.add_log(f"Ad posted by {ctx.author}")
                else:
                    await ctx.send(f"❌ Failed to post ad: {result}")
            
            except Exception as e:
                await ctx.send(f"❌ Error: {str(e)}")
        
        @self.command(name="my_ads")
        async def my_ads(ctx):
            """Show your active ads on Rolimons"""
            self.bot_data.increment_commands()
            
            try:
                if not rolimons_api.is_authenticated:
                    await ctx.send("❌ Not authenticated. Use `!login` first.")
                    return
                
                success, ads = await rolimons_api.get_active_ads()
                
                if success and ads:
                    embed = discord.Embed(
                        title="📋 Your Active Ads",
                        color=discord.Color.blue()
                    )
                    
                    for ad in ads[:10]:  # Show first 10 ads
                        embed.add_field(
                            name=f"Ad #{ad.get('id')}",
                            value=f"Created: {ad.get('created_at', 'N/A')}",
                            inline=False
                        )
                    
                    await ctx.send(embed=embed)
                else:
                    await ctx.send("❌ No active ads found.")
            
            except Exception as e:
                await ctx.send(f"❌ Error: {str(e)}")
        
        @self.command(name="search")
        async def search_item(ctx, *, query: str):
            """Search for an item on Rolimons
            
            Usage: !search item_name
            """
            self.bot_data.increment_commands()
            
            try:
                await ctx.send(f"🔍 Searching for `{query}`...")
                
                success, items = await rolimons_api.search_items(query)
                
                if success and items:
                    embed = discord.Embed(
                        title=f"Search Results for '{query}'",
                        color=discord.Color.gold()
                    )
                    
                    for item in items[:5]:  # Show first 5 results
                        embed.add_field(
                            name=item.get("name", "Unknown"),
                            value=f"ID: {item.get('id')}\nPrice: {item.get('price', 'N/A')}",
                            inline=False
                        )
                    
                    await ctx.send(embed=embed)
                else:
                    await ctx.send(f"❌ No items found for `{query}`.")
            
            except Exception as e:
                await ctx.send(f"❌ Error: {str(e)}")
        
        @self.command(name="price")
        async def item_price(ctx, item_id: str):
            """Get current price of an item
            
            Usage: !price item_id
            """
            self.bot_data.increment_commands()
            
            try:
                success, item_data = await rolimons_api.get_item_price(item_id)
                
                if success and item_data:
                    embed = discord.Embed(
                        title=item_data.get("name", "Unknown Item"),
                        color=discord.Color.green()
                    )
                    embed.add_field(name="ID", value=item_id, inline=True)
                    embed.add_field(name="Price", value=f"${item_data.get('price', 'N/A')}", inline=True)
                    embed.add_field(name="Demand", value=item_data.get("demand", "N/A"), inline=True)
                    
                    await ctx.send(embed=embed)
                else:
                    await ctx.send(f"❌ Item `{item_id}` not found.")
            
            except Exception as e:
                await ctx.send(f"❌ Error: {str(e)}")
    
    async def on_ready(self):
        """Called when the bot is ready"""
        print(f"✅ Bot logged in as {self.user}")
        print(f"📊 Connected to {len(self.guilds)} servers")
        print(f"🔗 Invite link: https://discord.com/api/oauth2/authorize?client_id={self.user.id}&permissions=8&scope=bot")
        
        self.bot_data.update_servers(self.guilds)
        self.bot_data.add_log(f"Bot started successfully")
        
        # Set bot status
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name=f"{COMMAND_PREFIX}help | Rolimons Trading"
            )
        )
    
    async def on_message(self, message: discord.Message):
        """Called when a message is received"""
        if message.author.bot:
            return
        
        self.bot_data.increment_messages()
        await self.process_commands(message)
    
    async def on_command_error(self, ctx, error):
        """Called when a command error occurs"""
        if isinstance(error, commands.CommandNotFound):
            await ctx.send(f"❌ Command not found. Use `{COMMAND_PREFIX}help` to see all commands.")
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send(f"❌ Missing parameter. Use `{COMMAND_PREFIX}help {ctx.command}` to see usage.")
        else:
            await ctx.send(f"❌ An error occurred: {str(error)}")
            print(f"Error: {error}")
        
        self.bot_data.add_log(f"Error: {error}")
    
    async def on_guild_join(self, guild):
        """Called when the bot joins a server"""
        print(f"✅ Joined server: {guild.name}")
        self.bot_data.update_servers(self.guilds)
        self.bot_data.add_log(f"Joined server: {guild.name}")
    
    async def on_guild_remove(self, guild):
        """Called when the bot leaves a server"""
        print(f"❌ Left server: {guild.name}")
        self.bot_data.update_servers(self.guilds)
        self.bot_data.add_log(f"Left server: {guild.name}")


async def main():
    """Main function to run the bot"""
    if not DISCORD_BOT_TOKEN:
        print("❌ Error: DISCORD_BOT_TOKEN not found in environment variables")
        print("Please create a .env file with your bot token")
        return
    
    bot = DiscordBot()
    
    try:
        await bot.start(DISCORD_BOT_TOKEN)
    except KeyboardInterrupt:
        print("\n⚠️ Shutting down bot...")
        await bot.close()
    except Exception as e:
        print(f"❌ Error starting bot: {e}")


if __name__ == "__main__":
    asyncio.run(main())
