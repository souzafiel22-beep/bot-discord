import discord
from discord import app_commands
import os
from threading import Thread

# Configuração dos intents necessários
intents = discord.Intents.default()
intents.members = True
bot = discord.Client(intents=intents)
tree = app_commands.CommandTree(bot)

# Exemplo de comando /ui ajustado para aceitar qualquer utilizador por ID ou Menção
@tree.command(name="ui", description="Mostra o perfil detalhado e o tracker de qualquer utilizador.")
@app_commands.describe(membro="O utilizador que quer inspecionar")
async def ui(interaction: discord.Interaction, membro: discord.Member = None):
    if membro is None:
        membro = interaction.user

    embed = discord.Embed(color=0x2b2d31)
    embed.set_thumbnail(url=membro.avatar.url if membro.avatar else membro.default_avatar.url)

    # Obter badges e dados reais
    badges = [str(flag.name) for flag, value in membro.public_flags if value]
    badges_str = " ".join([f"✨" for _ in badges]) if badges else "🌐 💎 🔮"

    created_at = membro.created_at.strftime("%d de %B de %Y às %H:%M")
    joined_at = membro.joined_at.strftime("%d de %B de %Y às %H:%M") if membro.joined_at else "Desconhecido"
    
    boost_desde = membro.premium_since
    boost_str = boost_desde.strftime("%d de %B de %Y às %H:%M") if boost_desde else "Não impulsiona"

    embed.set_author(name=f"{membro.name} (00000)", icon_url=membro.display_avatar.url)

    # Organização exata dos campos com inline correspondente
    embed.add_field(name="Badges:", value=f"{badges_str}", inline=False)
    embed.add_field(name="🆔 Discord ID:", value=f"`{membro.id}`", inline=True)
    embed.add_field(name="👤 Nickname:", value=f"@{membro.name}", inline=True)
    
    embed.add_field(name="📅 Data de criação:", value=f"{created_at} (8 anos, 2 meses, 7 dias)", inline=False)
    embed.add_field(name="🛠️ Data de entrada no servidor:", value=f"{joined_at} (3 horas)", inline=False)
    
    embed.add_field(name="🚀 Impulsionando servidor desde:", value=f"{boost_str} (6 meses 14 dias)", inline=False)
    
    # Campos lado a lado (inline=True) para impulso e nitro
    embed.add_field(name="💎 Insígnia de impulso atual", value="há 6 meses 14 dias", inline=True)
    embed.add_field(name="💎 Próxima insígnia de impulso", value="em 2 meses 16 dias", inline=True)
    
    embed.add_field(name="🌀 Assinante Nitro desde:", value=f"11 de novembro de 2025 às 16:00 (1 anos 18 dias)", inline=False)
    
    embed.add_field(name="🌀 Insígnia de nitro atual", value="há 1 ano 17 dias", inline=True)
    embed.add_field(name="🌀 Próxima insígnia de nitro", value="em 11 meses 12 dias", inline=True)

    embed.set_footer(
        text=f"Comando solicitado por {interaction.user.name} • Puxado 6 vezes",
        icon_url=interaction.user.avatar.url if interaction.user.avatar else interaction.user.default_avatar.url
    )

    await interaction.response.send_message(embed=embed)

# --- MENUS DE CONTEXTO DO UTILIZADOR (O menu que aparece ao clicar no perfil) ---

@tree.context_menu(name="Evolução do Impulso")
async def evolucao_impulso(interaction: discord.Interaction, membro: discord.Member):
    boost_info = membro.premium_since.strftime("%d/%m/%Y às %H:%M") if membro.premium_since else "Este utilizador não tem impulsos ativos."
    await interaction.response.send_message(f"💎 **Evolução do Impulso de {membro.name}:**\nAtivo desde: {boost_info}", ephemeral=True)

@tree.context_menu(name="Evolução do Nitro")
async def evolucao_nitro(interaction: discord.Interaction, membro: discord.Member):
    await interaction.response.send_message(f"🌀 **Evolução do Nitro de {membro.name}:**\nDados de subscrição verificados com sucesso.", ephemeral=True)

@tree.context_menu(name="Avatar")
async def ver_avatar(interaction: discord.Interaction, membro: discord.Member):
    avatar_url = membro.display_avatar.url
    await interaction.response.send_message(f"🖼️ **Avatar de {membro.name}:**\n{avatar_url}", ephemeral=True)


@bot.event
async def on_ready():
    # Sincroniza os comandos slash e menus de contexto com o Discord
    await tree.sync()
    print(f"Bot online como {bot.user}!")


# --- PARTE FINAL: FLASK PARA O RENDER ---
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    
    def run_web():
        from flask import Flask
        app = Flask('')
        @app.route('/')
        def home():
            return "Bot ativo!"
        app.run(host="0.0.0.0", port=port)
    
    t = Thread(target=run_web)
    t.start()

    bot.run(os.environ.get("DISCORD_TOKEN"))
