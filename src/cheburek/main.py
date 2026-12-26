import asyncio
import io
import os
import random

import discord
from cheburek_core import Cheburek, errors
from dotenv import load_dotenv
from PIL import Image

from . import embed_errors

load_dotenv()

cheburek = Cheburek(
    max_images_size_per_guild=float(os.environ["MAX_IMAGES_SIZE_PER_GUILD"]) * 1024**2
)

intents = discord.Intents.default()
intents.message_content = True

bot = discord.Bot(intents=intents)


@bot.event
async def on_ready():
    print(f"🥟 Logged in as {bot.user}!")


@bot.event
async def on_message(ctx: discord.Message):
    if ctx.author.bot or not ctx.guild:
        return

    guild_id = str(ctx.guild.id)

    cheburek.process_message(guild_id, ctx.content)

    # Process attachments

    for a in ctx.attachments:
        if not a.content_type or not a.content_type.startswith("image/"):
            continue

        data = await a.read()
        image = Image.open(io.BytesIO(data))
        image.load()

        cheburek.save_image(guild_id, image)

    # Reply when someone mentions/replies to bot

    mentioned = bot.user in ctx.mentions

    replied = (
        ctx.reference is not None
        and isinstance(ctx.reference.resolved, discord.Message)
        and ctx.reference.resolved.author == bot.user
    )

    if mentioned or replied:
        message = cheburek.generate_message(guild_id, max_length=12)
        await ctx.reply(message)
    else:
        if random.random() < float(os.environ["MESSAGE_CHANCE"]):
            await asyncio.sleep(2)

            if random.random() < float(os.environ["IMAGE_CHANCE"]):
                try:
                    meme = cheburek.create_meme(guild_id)

                    with io.BytesIO() as image_binary:
                        meme.save(image_binary, "PNG")
                        image_binary.seek(0)

                        await ctx.channel.send(
                            file=discord.File(fp=image_binary, filename="meme.png")
                        )
                except errors.NotEnoughWordsError, errors.NotEnoughImagesError:
                    pass
            else:
                message = cheburek.generate_message(guild_id, max_length=12)
                await ctx.channel.send(message)


@bot.command(
    description="Generate a message",
    description_localizations={"ru": "Сгенерировать сообщение"},
)
async def generate(interaction: discord.Interaction):
    if not interaction.guild_id:
        return

    guild_id = str(interaction.guild_id)

    await interaction.response.defer()

    try:
        message = cheburek.generate_message(guild_id, max_length=12)
        await interaction.respond(message)
    except errors.NotEnoughWordsError:
        await interaction.respond(embed=embed_errors.not_enough_words_embed)


@bot.command(
    description="Generate a Jacque Fresco meme",
    description_localizations={"ru": "Сгенерировать мем Жак Фреско"},
)
async def fresco(interaction: discord.Interaction):
    if not interaction.guild_id:
        return

    guild_id = str(interaction.guild_id)

    await interaction.response.defer()

    try:
        fresco = cheburek.create_fresco(guild_id)

        with io.BytesIO() as image_binary:
            fresco.save(image_binary, "PNG")
            image_binary.seek(0)

            await interaction.respond(
                file=discord.File(fp=image_binary, filename="fresco.png")
            )
    except errors.NotEnoughWordsError:
        await interaction.respond(embed=embed_errors.not_enough_words_embed)


@bot.command(
    description="Generate a demotivator",
    description_localizations={"ru": "Сгенерировать демотиватор"},
)
async def demotivator(interaction: discord.Interaction):
    if not interaction.guild_id:
        return

    guild_id = str(interaction.guild_id)

    await interaction.response.defer()

    try:
        demotivator = cheburek.create_demotivator(guild_id)

        with io.BytesIO() as image_binary:
            demotivator.save(image_binary, "PNG")
            image_binary.seek(0)

            await interaction.respond(
                file=discord.File(fp=image_binary, filename="demotivator.png")
            )
    except errors.NotEnoughWordsError:
        await interaction.respond(embed=embed_errors.not_enough_words_embed)
    except errors.NotEnoughImagesError:
        await interaction.respond(embed=embed_errors.not_enough_images_embed)


@bot.command(
    description="Generate a meme",
    description_localizations={"ru": "Сгенерировать мем"},
)
async def meme(interaction: discord.Interaction):
    if not interaction.guild_id:
        return

    guild_id = str(interaction.guild_id)

    await interaction.response.defer()

    try:
        meme = cheburek.create_meme(guild_id)

        with io.BytesIO() as image_binary:
            meme.save(image_binary, "PNG")
            image_binary.seek(0)

            await interaction.respond(
                file=discord.File(fp=image_binary, filename="meme.png")
            )
    except errors.NotEnoughWordsError:
        await interaction.respond(embed=embed_errors.not_enough_words_embed)
    except errors.NotEnoughImagesError:
        await interaction.respond(embed=embed_errors.not_enough_images_embed)


@bot.command(
    description="Display statistics",
    description_localizations={"ru": "Показать статистику"},
)
async def stats(interaction: discord.Interaction):
    if not interaction.guild_id:
        return

    guild_id = str(interaction.guild_id)

    words = cheburek.get_words_count(guild_id)
    images = cheburek.get_images_count(guild_id)

    if interaction.guild:
        name = interaction.guild.name
    else:
        name = interaction.guild_id

    embed = discord.Embed(
        title=f"Статистика ({name})",
        description="Количество изученных данных",
        color=discord.Color.orange(),
    )

    embed.add_field(name="📖 Слова", value=f"{words} слов")
    embed.add_field(name="🌅 Картинки", value=f"{images} картинок")

    embed.set_footer(text="Данные могут периодически сбрасываться.")

    await interaction.response.send_message(embed=embed)


bot.run(os.environ["TOKEN"])
