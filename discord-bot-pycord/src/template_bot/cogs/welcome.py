import discord
from discord.ext import commands

from .. import roles, storage


class Welcome(commands.Cog):
    """Greets new members and optionally assigns an auto-role.

    Both are configured per-guild via `/settings welcome_channel` and
    `/settings auto_role`.
    """

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member) -> None:
        channel_id = storage.get(member.guild.id, "welcome_channel_id")
        if channel_id:
            channel = member.guild.get_channel(channel_id)
            if isinstance(channel, discord.TextChannel):
                await channel.send(f"👋 Welcome to the server, {member.mention}!")

        role_id = storage.get(member.guild.id, "auto_role_id")
        if role_id:
            role = member.guild.get_role(role_id)
            if role is not None:
                await member.add_roles(role, reason="Auto-role on join")

    @discord.slash_command(name="role", description="Give yourself one of the roles an admin made self-assignable")
    async def role(self, ctx: discord.ApplicationContext, role: discord.Role) -> None:
        if not roles.is_self_assignable(ctx.guild.id, role):
            await ctx.respond(f"**{role.name}** is not a self-assignable role.", ephemeral=True)
            return
        await ctx.author.add_roles(role, reason="Self-assigned via /role")
        await ctx.respond(f"✅ You now have the **{role.name}** role.", ephemeral=True)


def setup(bot: commands.Bot) -> None:
    bot.add_cog(Welcome(bot))
