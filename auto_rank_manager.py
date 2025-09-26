"""
Automatic rank assignment system for disciple ranks
Automatically assigns the highest rank a user qualifies for based on points
"""

import discord
import logging
from typing import Optional, List
from bot.utils import DISCIPLE_ROLES

logger = logging.getLogger(__name__)

class AutoRankManager:
    """Manages automatic rank assignment based on points"""
    
    def __init__(self, bot):
        self.bot = bot
        
    def get_highest_qualifying_rank(self, points: int) -> Optional[int]:
        """
        Get the highest rank role ID that a user qualifies for based on points
        Returns None if user doesn't qualify for any rank
        """
        qualifying_rank = None
        highest_points = 0
        
        for role_id, role_data in DISCIPLE_ROLES.items():
            required_points = role_data["points"]
            if points >= required_points and required_points >= highest_points:
                qualifying_rank = role_id
                highest_points = required_points
                
        return qualifying_rank
    
    def get_disciple_roles_from_member(self, member: discord.Member) -> List[discord.Role]:
        """Get all disciple roles that a member currently has"""
        disciple_roles = []
        for role in member.roles:
            if role.id in DISCIPLE_ROLES:
                disciple_roles.append(role)
        return disciple_roles
    
    async def update_member_rank(self, member: discord.Member, points: int) -> bool:
        """
        Update a member's rank based on their points
        Removes old disciple ranks and assigns the highest qualifying rank
        Returns True if rank was changed, False otherwise
        """
        try:
            # Get the highest rank this user qualifies for
            target_rank_id = self.get_highest_qualifying_rank(points)
            
            # Get current disciple roles
            current_disciple_roles = self.get_disciple_roles_from_member(member)
            
            # Check if user already has the correct rank
            if target_rank_id:
                target_role = member.guild.get_role(target_rank_id)
                if not target_role:
                    logger.error(f"Target role {target_rank_id} not found in guild {member.guild.id}")
                    return False
                
                # If user already has this exact rank and no other disciple ranks, no change needed
                if (target_role in member.roles and 
                    len(current_disciple_roles) == 1 and 
                    current_disciple_roles[0].id == target_rank_id):
                    logger.debug(f"Member {member.display_name} already has correct rank {target_role.name}")
                    return False
                
                # Remove all current disciple roles first
                if current_disciple_roles:
                    try:
                        await member.remove_roles(*current_disciple_roles, reason="Auto rank update: removing old disciple ranks")
                        logger.info(f"Removed disciple roles from {member.display_name}: {[role.name for role in current_disciple_roles]}")
                    except discord.Forbidden:
                        logger.error(f"Bot lacks permission to remove roles from {member.display_name}")
                        return False
                    except discord.HTTPException as e:
                        logger.error(f"HTTP error removing roles from {member.display_name}: {e}")
                        return False
                
                # Add the new rank
                try:
                    await member.add_roles(target_role, reason="Auto rank update: assigning new rank based on points")
                    logger.info(f"Assigned {target_role.name} to {member.display_name} ({points} points)")
                    
                    
                    return True
                except discord.Forbidden:
                    logger.error(f"Bot lacks permission to add {target_role.name} to {member.display_name}")
                    return False
                except discord.HTTPException as e:
                    logger.error(f"HTTP error adding {target_role.name} to {member.display_name}: {e}")
                    return False
            
            else:
                # User doesn't qualify for any rank, remove all disciple roles
                if current_disciple_roles:
                    try:
                        await member.remove_roles(*current_disciple_roles, reason="Auto rank update: user no longer qualifies for disciple ranks")
                        logger.info(f"Removed all disciple roles from {member.display_name} (insufficient points: {points})")
                        return True
                    except discord.Forbidden:
                        logger.error(f"Bot lacks permission to remove roles from {member.display_name}")
                        return False
                    except discord.HTTPException as e:
                        logger.error(f"HTTP error removing roles from {member.display_name}: {e}")
                        return False
                else:
                    logger.debug(f"Member {member.display_name} has no disciple roles and insufficient points ({points})")
                
                return False
                
        except Exception as e:
            logger.error(f"Error updating rank for {member.display_name}: {e}")
            return False
    
    
    async def check_all_members_ranks(self, guild: discord.Guild):
        """
        Check and update ranks for all members in a guild
        Useful for initial setup or bulk updates
        """
        if not hasattr(self.bot, 'leaderboard_manager') or not self.bot.leaderboard_manager:
            logger.error("Leaderboard manager not available for bulk rank check")
            return
            
        updated_count = 0
        for member in guild.members:
            if member.bot:
                continue
                
            try:
                # Get member's current points
                user_data = await self.bot.leaderboard_manager.get_user_stats(guild.id, member.id)
                points = user_data.get('points', 0) if user_data else 0
                
                # Update their rank
                if await self.update_member_rank(member, points):
                    updated_count += 1
                    
            except Exception as e:
                logger.error(f"Error checking rank for {member.display_name}: {e}")
                
        logger.info(f"Bulk rank check complete for {guild.name}: {updated_count} members updated")