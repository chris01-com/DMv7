
"""
Rank progress commands for checking requirements
"""

import discord
from discord.ext import commands
from discord import app_commands
import logging
from bot.utils import create_success_embed, create_error_embed, create_info_embed, Colors, ENHANCED_RANK_REQUIREMENTS, get_rank_title_by_points, get_next_rank_info

logger = logging.getLogger(__name__)

class RankProgressCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def cog_load(self):
        """Initialize when cog loads"""
        logger.info("✅ Rank progress commands cog loaded successfully")
    
    def get_components(self):
        """Get database and leaderboard manager components lazily"""
        database = None
        leaderboard_manager = None
        
        if hasattr(self.bot, 'sql_database') and self.bot.sql_database:
            database = self.bot.sql_database
        if hasattr(self.bot, 'leaderboard_manager') and self.bot.leaderboard_manager:
            leaderboard_manager = self.bot.leaderboard_manager
            
        return database, leaderboard_manager

    # Note: Rank requirements checking has been removed
    # Disciple ranks are now automatically assigned based on points

    # Note: Rank progress viewing has been removed
    # Disciple ranks are now automatically assigned based on points
    # Use the regular leaderboard commands to view your current points and rank

async def setup(bot):
    await bot.add_cog(RankProgressCommands(bot))
