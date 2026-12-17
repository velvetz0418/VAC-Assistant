
import os
import discord
from discord import app_commands
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = int(os.getenv("GUILD_ID", "0"))
ARTIST_ROLE_ID = int(os.getenv("ARTIST_ROLE_ID", "0"))
GALLERY_CHANNEL_ID = int(os.getenv("GALLERY_CHANNEL_ID", "0"))

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    guild = discord.Object(id=GUILD_ID)
    bot.tree.copy_global_to(guild=guild)
    await bot.tree.sync(guild=guild)
    print(f"VAC Assistant online: {bot.user}")


@bot.tree.command(name="작품등록", description="VAC 갤러리에 작품을 등록합니다.")
@app_commands.describe(
    title="작품명",
    description="작품 설명",
    for_sale="판매 여부",
    price="판매 가격 (Gold)",
    image_url="작품 이미지 URL"
)
@app_commands.choices(for_sale=[
    app_commands.Choice(name="판매", value="판매"),
    app_commands.Choice(name="비판매", value="비판매")
])
async def register_art(
    interaction: discord.Interaction,
    title: str,
    description: str,
    for_sale: app_commands.Choice[str],
    price: int = 0,
    image_url: str = ""
):
    if not isinstance(interaction.user, discord.Member):
        await interaction.response.send_message(
            "서버 안에서만 사용할 수 있어요.", ephemeral=True
        )
        return

    if not any(role.id == ARTIST_ROLE_ID for role in interaction.user.roles):
        await interaction.response.send_message(
            "작가 역할이 있어야 작품을 등록할 수 있어요.",
            ephemeral=True
        )
        return

    if for_sale.value == "판매" and price <= 0:
        await interaction.response.send_message(
            "판매 작품은 Gold 가격을 입력해야 해요.",
            ephemeral=True
        )
        return

    if for_sale.value == "비판매":
        price = 0

    channel = interaction.guild.get_channel(GALLERY_CHANNEL_ID)

    if channel is None:
        await interaction.response.send_message(
            "작품 전시 채널을 찾을 수 없어요.",
            ephemeral=True
        )
        return

    embed = discord.Embed(
        title=title,
        description=description,
        color=discord.Color.purple()
    )

    embed.add_field(name="작가", value=interaction.user.mention)
    embed.add_field(name="판매 여부", value=for_sale.value)

    if for_sale.value == "판매":
        embed.add_field(name="가격", value=f"{price:,} Gold")

    if image_url:
        embed.set_image(url=image_url)

    embed.set_footer(text="Velvet Art Corporation · Gallery")

    await channel.send(embed=embed)

    await interaction.response.send_message(
        "작품이 갤러리에 등록됐어요!",
        ephemeral=True
    )


if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN 환경 변수가 설정되지 않았어요.")

if not all([GUILD_ID, ARTIST_ROLE_ID, GALLERY_CHANNEL_ID]):
    raise RuntimeError("서버 ID, 작가 역할 ID, 전시 채널 ID를 설정해 주세요.")

bot.run(TOKEN)
