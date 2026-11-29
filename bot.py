import os
import discord
from discord import app_commands
from discord.ext import commands
from datetime import datetime
from flask import Flask
from threading import Thread

# --- SISTEMA DE KEEP-ALIVE ---
app = Flask('')

@app.route('/')
def home():
    return "Bot de tracker está online e operacional!"

def run_flask():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run_flask)
    t.start()
# -----------------------------

intents = discord.Intents.default()
intents.members = True
intents.presences = True
intents.message_content = True

class MinimalTrackerBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        await self.tree.sync()
        print(f"Bot conectado como {self.user}")

bot = MinimalTrackerBot()

def calculate_time_difference(target_date: datetime):
    now = datetime.now(target_date.tzinfo)
    diff = now - target_date
    
    years = diff.days // 365
    months = (diff.days % 365) // 30
    days = (diff.days % 365) % 30
    
    parts = []
    if years > 0:
        parts.append(f"{years} {'ano' if years == 1 else 'anos'}")
    if months > 0:
        parts.append(f"{months} {'mês' if months == 1 else 'meses'}")
    if days > 0 or not parts:
        parts.append(f"{days} {'dia' if days == 1 else 'dias'}")
        
    return f"{target_date.strftime('%d de %B de %Y às %H:%M')} ({', '.join(parts)})"

@bot.tree.command(name="ui", description="Mostra o perfil detalhado e minimalista de um utilizador.")
@app_commands.describe(membro="O utilizador que quer inspecionar")
async def ui(interaction: discord.Interaction, membro: discord.Member = None):
    if membro is None:
        membro = interaction.user

    embed = discord.Embed(color=0x2b2d31)
    embed.set_thumbnail(url=membro.avatar.url if membro.avatar else membro.default_avatar.url)

    badges = [str(flag.name) for flag, value in membro.public_flags if value]
    badges_str = " ".join(badges) if badges else "Nenhuma insígnia pública"

    created_at = calculate_time_difference(membro.created_at)
    joined_at = calculate_time_difference(membro.joined_at) if membro.joined_at else "Desconhecido"
    boost_since = calculate_time_difference(membro.premium_since) if membro.premium_since else "Não impulsiona o servidor"

    embed.add_field(name="Badges", value=f"💎 {badges_str}", inline=False)
    embed.add_field(name="🆔 Discord ID", value=f"`{membro.id}`", inline=False)
    embed.add_field(name="👤 Nickname", value=f"@{membro.name}", inline=False)
    embed.add_field(name="📅 Data de criação", value=created_at, inline=False)
    embed.add_field(name="📥 Data de entrada no servidor", value=joined_at, inline=False)
    embed.add_field(name="🚀 Impulsionando servidor desde", value=boost_since, inline=False)
    embed.add_field(name="🌀 Assinante Nitro desde:", value="Ativo", inline=False)
    embed.add_field(name="🌀 Insígnia de nitro atual", value="Ativa", inline=True)
    embed.add_field(name="🌀 Próxima insígnia de nitro", value="Em breve", inline=True)
    embed.set_footer(
        text=f"Comando solicitado por {interaction.user.name} • Puxado recentemente",
        icon_url=interaction.user.avatar.url if interaction.user.avatar else interaction.user.default_avatar.url
    )

    await interaction.response.send_message(embed=embed)

import os
from threading import Thread

if __name__ == "__main__":
    # Inicia o servidor Flask para o Keep-Alive na porta dinâmica do Render
    port = int(os.environ.get("PORT", 10000))
    
    def run_web():
        app.run(host="0.0.0.0", port=port)
    
    # Coloca o Flask a correr numa thread em background
    t = Thread(target=run_web)
    t.start()

    # Inicia o bot do Discord utilizando a variável de ambiente segura do Render
    bot.run(os.environ.get("DISCORD_TOKEN"))
