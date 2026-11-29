import discord
from discord import app_commands
from discord.ui import View, Select, Button
from datetime import datetime

# --- LÓGICA DE CÁLCULO DE NITRO E DATAS ---
def calcular_tempo_decorrido(data_inicio):
    if not data_inicio:
        return None, "Não aplicável"
    
    agora = datetime.utcnow()
    diferenca = agora - data_inicio.replace(tzinfo=None)
    dias = diferenca.days
    anos = dias // 365
    meses = (dias % 365) // 30
    dias_restantes = (dias % 365) % 30
    
    texto_tempo = []
    if anos > 0:
        texto_tempo.append(f"{anos} {'ano' if anos == 1 else 'anos'}")
    if meses > 0:
        texto_tempo.append(f"{meses} {'mês' if meses == 1 else 'meses'}")
    if dias_restantes > 0 or not texto_tempo:
        texto_tempo.append(f"{dias_restantes} {'dia' if dias_restantes == 1 else 'dias'}")
        
    return f"há {' '.join(texto_tempo)}", data_inicio.strftime("%d de %B de %Y às %H:%M")

# --- MENU INTERATIVO DE SELECIONAR MEMBROS ---
class PerfilSelect(Select):
    def __init__(self, guild: discord.Guild):
        options = []
        # Lista os primeiros 25 membros do servidor para o menu suspenso
        for member in guild.members[:25]:
            options.append(
                discord.SelectOption(
                    label=member.name,
                    description=f"ID: {member.id}",
                    emoji="👤"
                )
            )
        super().__init__(placeholder="🔍 Seleciona um membro para ver a ficha...", min_values=1, max_values=1, options=options)

    async def callback(self, interaction: discord.Interaction):
        membro = interaction.guild.get_member(int(self.values[0]))
        if not membro:
            return await interaction.response.send_message("Membro não encontrado.", ephemeral=True)

        embed = gerar_embed_perfil(membro, interaction.user)
        await interaction.response.send_message(embed=embed, ephemeral=True)

class PainelFichaView(View):
    def __init__(self, guild: discord.Guild):
        super().__init__(timeout=None)
        self.add_item(PerfilSelect(guild))

# --- GERADOR DO EMBED MINIMALISTA E COMPLETO ---
def gerar_embed_perfil(membro: discord.Member, solicitante: discord.User):
    embed = discord.Embed(color=0x2b2d31)
    embed.set_thumbnail(url=membro.avatar.url if membro.avatar else membro.default_avatar.url)

    # Badges oficiais do Discord
    badges_list = []
    flags = membro.public_flags
    if flags.staff: badges_list.append("🛡️")
    if flags.partner: badges_list.append("🤝")
    if flags.hypesquad: badges_list.append("🏠")
    if flags.hypesquad_bravery: badges_list.append("🟢")
    if flags.hypesquad_brilliance: badges_list.append("🟣")
    if flags.hypesquad_balance: badges_list.append("🔴")
    if flags.early_supporter: badges_list.append("💎")
    if flags.active_developer: badges_list.append("🛠️")
    
    badges_str = " ".join(badges_list) if badges_list else "Nenhuma insígnia pública"

    # Datas formatadas
    created_at, tempo_criacao = calcular_tempo_decorrido(membro.created_at)
    joined_at, tempo_entrada = calcular_tempo_decorrido(membro.joined_at)
    boost_str, boost_data = calcular_tempo_decorrido(membro.premium_since)

    embed.set_author(name=f"{membro.name} ({membro.id})", icon_url=membro.display_avatar.url)

    # Campos organizados de forma limpa e minimalista
    embed.add_field(name="Badges:", value=badges_str, inline=False)
    embed.add_field(name="🆔 Discord ID:", value=f"`{membro.id}`", inline=True)
    embed.add_field(name="👤 Nickname:", value=f"@{membro.name}", inline=True)
    
    embed.add_field(name="📅 Data de criação:", value=f"{membro.created_at.strftime('%d/%m/%Y')} ({created_at})", inline=False)
    embed.add_field(name="🛠️ Entrada no servidor:", value=f"{membro.joined_at.strftime('%d/%m/%Y')} ({joined_at})" if membro.joined_at else "Desconhecido", inline=False)
    
    if membro.premium_since:
        embed.add_field(name="🚀 Impulsionando desde:", value=f"{boost_data} ({boost_str})", inline=False)
        embed.add_field(name="💎 Insígnia de impulso", value=f"{boost_str}", inline=True)
        embed.add_field(name="💎 Próxima insígnia", value="Em progresso", inline=True)
    else:
        embed.add_field(name="🚀 Impulsionando servidor:", value="Não impulsiona atualmente", inline=False)

    embed.set_footer(
        text=f"Comando solicitado por {solicitante.name} • Sistema Minimalista",
        icon_url=solicitante.avatar.url if solicitante.avatar else solicitante.default_avatar.url
    )
    return embed

# --- COMANDOS DO BOT ---

@tree.command(name="ui", description="Mostra o perfil detalhado e o tracker minimalista de um utilizador.")
@app_commands.describe(membro="O utilizador que quer inspecionar")
async def ui(interaction: discord.Interaction, membro: discord.Member = None):
    if membro is None:
        membro = interaction.user
    embed = gerar_embed_perfil(membro, interaction.user)
    await interaction.response.send_message(embed=embed)

@tree.command(name="painel", description="Envia o painel interativo de fichas e seleção de membros.")
@app_commands
