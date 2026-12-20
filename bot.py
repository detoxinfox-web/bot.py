# python | bot.py | embed + bouton toggle de rôle (slash /panel) | Python 3.10+, discord.py 2.x
import os

import discord
from discord import app_commands
from discord.ext import commands

TOKEN = os.environ["DISCORD_TOKEN"]
ROLE_ID = 1584237794451136566
OWNER_ID = 607270373532237835  # seul utilisateur autorisé à poster le panel
GUILD_ID = 1508080245075476572  # sync de la commande sur ce serveur uniquement


class ClaimView(discord.ui.View):
    def __init__(self) -> None:
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Récupérer le rôle",
        emoji="🌸",
        style=discord.ButtonStyle.success,
        custom_id="claim_role:toggle",
    )
    async def claim(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        guild = interaction.guild
        member = interaction.user
        if guild is None or not isinstance(member, discord.Member):
            await interaction.response.send_message("Utilisable uniquement sur un serveur.", ephemeral=True)
            return

        role = guild.get_role(ROLE_ID)
        if role is None:
            await interaction.response.send_message("Le rôle configuré est introuvable.", ephemeral=True)
            return

        try:
            if role in member.roles:
                await member.remove_roles(role, reason="Bouton de rôle")
                msg = f"Rôle {role.mention} retiré."
            else:
                await member.add_roles(role, reason="Bouton de rôle")
                msg = f"Rôle {role.mention} ajouté !"
        except discord.Forbidden:
            msg = "Je n'ai pas la permission de gérer ce rôle (hiérarchie ou permission manquante)."
        except discord.HTTPException:
            msg = "Erreur Discord, réessaie dans un instant."

        await interaction.response.send_message(msg, ephemeral=True)


class RoleBot(commands.Bot):
    def __init__(self) -> None:
        super().__init__(command_prefix=commands.when_mentioned, intents=discord.Intents.default())

    async def setup_hook(self) -> None:
        self.add_view(ClaimView())  # le bouton survit aux redémarrages
        if GUILD_ID:
            guild = discord.Object(id=GUILD_ID)
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
        else:
            await self.tree.sync()


bot = RoleBot()


@bot.tree.command(name="panel", description="Poste l'embed avec le bouton de rôle")
@app_commands.guild_only()
async def panel(interaction: discord.Interaction) -> None:
    if interaction.user.id != OWNER_ID:
        await interaction.response.send_message("Tu n'as pas accès à cette commande.", ephemeral=True)
        return

    embed = discord.Embed(
        title="Choisis ton rôle",
        description="Clique sur le bouton pour obtenir le rôle.\nClique à nouveau pour le retirer.",
        color=discord.Color.pink(),
    )
    await interaction.channel.send(embed=embed, view=ClaimView())
    await interaction.response.send_message("Panel posté.", ephemeral=True)


@bot.event
async def on_ready() -> None:
    print(f"Connecté en tant que {bot.user} (id={bot.user.id})")


bot.run(TOKEN)
