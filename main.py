import asyncio
import io
import os
import random
import re

import discord
from cheburek_core import Chain, MemeGenerator
from dotenv import load_dotenv
from PIL import Image

load_dotenv()

chain = Chain()
meme_gen = MemeGenerator(
    max_images_size_per_guild=float(os.environ["MAX_IMAGES_SIZE_PER_GUILD"]) * 1024**2
)

intents = discord.Intents.default()
intents.message_content = True

bot = discord.Bot(intents=intents)


def get_error_embed(description: str):
    return discord.Embed(
        title="Ошибка",
        description=description,
        color=discord.Color.red(),
    )


@bot.event
async def on_ready():
    print(f"🥟 Logged in as {bot.user}!")


@bot.event
async def on_message(ctx: discord.Message):
    if ctx.author.bot or not ctx.guild:
        return

    guild_id = str(ctx.guild.id)

    # Clean up and process the words

    clean_content = re.sub(
        r"https?:\/\/[^\s)\]]+",
        "",
        ctx.content,
    )
    clean_content = re.sub(r"<@(!|&)?\d+>", "", clean_content)
    clean_content = re.sub(r"\s+", " ", clean_content).strip()

    words = clean_content.split(" ")
    chain.process_words(guild_id, words)

    # Process attachments too

    for a in ctx.attachments:
        if not a.content_type or not a.content_type.startswith("image/"):
            continue

        data = await a.read()
        image = Image.open(io.BytesIO(data))
        image.load()

        meme_gen.save_image(guild_id, image)

    # Reply when someone mentioned/replied to the bot

    mentioned = bot.user in ctx.mentions

    replied = (
        ctx.reference is not None
        and isinstance(ctx.reference.resolved, discord.Message)
        and ctx.reference.resolved.author == bot.user
    )

    if mentioned or replied:
        try:
            message = chain.generate_message(random.randint(2, 12), guild_id)
            await ctx.reply(message)
        except Exception as e:
            print("Failed to reply a message:", e)
    else:
        if random.random() < float(os.environ["MESSAGE_CHANCE"]):
            await asyncio.sleep(2)

            if random.random() < float(os.environ["IMAGE_CHANCE"]):
                if not chain.get_words_count(guild_id):
                    return

                if not meme_gen.get_images_count(guild_id):
                    return

                message1 = chain.generate_message(random.randint(2, 8), guild_id)
                message2 = chain.generate_message(random.randint(2, 8), guild_id)
                img = meme_gen.get_random_image(guild_id)

                meme = meme_gen.create_meme(message1, message2, img)

                with io.BytesIO() as image_binary:
                    meme.save(image_binary, "PNG")
                    image_binary.seek(0)

                    await ctx.channel.send(
                        file=discord.File(fp=image_binary, filename="meme.png")
                    )
            else:
                try:
                    message = chain.generate_message(random.randint(2, 12), guild_id)
                    await ctx.channel.send(message)
                except Exception as e:
                    print("Failed to send message:", e)


@bot.command(
    description="Generate a message",
    description_localizations={"ru": "Сгенерировать сообщение"},
)
async def generate(interaction: discord.Interaction):
    if not interaction.guild_id:
        return

    guild_id = str(interaction.guild_id)

    if chain.get_words_count(guild_id) == 0:
        await interaction.respond(
            embed=get_error_embed(
                "Не хватает слов! Отправьте больше сообщений и повторите команду."
            )
        )
        return

    message = chain.generate_message(random.randint(2, 12), guild_id)

    await interaction.response.send_message(message)


@bot.command(
    description="Generate a Jacque Fresco meme",
    description_localizations={"ru": "Сгенерировать мем Жак Фреско"},
)
async def fresco(interaction: discord.Interaction):
    if not interaction.guild_id:
        return

    guild_id = str(interaction.guild_id)

    await interaction.response.defer()

    if chain.get_words_count(guild_id) == 0:
        await interaction.respond(
            embed=get_error_embed(
                "Не хватает слов! Отправьте больше сообщений и повторите команду.",
            )
        )
        return

    message = chain.generate_message(random.randint(2, 8), guild_id)

    meme = meme_gen.create_fresco(message)

    with io.BytesIO() as image_binary:
        meme.save(image_binary, "PNG")
        image_binary.seek(0)

        await interaction.respond(
            file=discord.File(fp=image_binary, filename="fresco.png")
        )


@bot.command(
    description="Generate a demotivator",
    description_localizations={"ru": "Сгенерировать демотиватор"},
)
async def demotivator(interaction: discord.Interaction):
    if not interaction.guild_id:
        return

    guild_id = str(interaction.guild_id)

    await interaction.response.defer()

    if not chain.get_words_count(guild_id):
        await interaction.respond(
            embed=get_error_embed(
                "Не хватает слов! Отправьте больше сообщений и повторите команду."
            )
        )
        return

    if not meme_gen.get_images_count(guild_id):
        await interaction.respond(
            embed=get_error_embed(
                "Не хватает картинок! Отправьте больше картинок и повторите команду."
            )
        )
        return

    message = chain.generate_message(random.randint(2, 8), guild_id)
    img = meme_gen.get_random_image(guild_id)

    meme = meme_gen.create_demotivator(message, img)

    with io.BytesIO() as image_binary:
        meme.save(image_binary, "PNG")
        image_binary.seek(0)

        await interaction.respond(
            file=discord.File(fp=image_binary, filename="demotivator.png")
        )


@bot.command(
    description="Generate a meme",
    description_localizations={"ru": "Сгенерировать мем"},
)
async def meme(interaction: discord.Interaction):
    if not interaction.guild_id:
        return

    guild_id = str(interaction.guild_id)

    await interaction.response.defer()

    if not chain.get_words_count(guild_id):
        await interaction.respond(
            embed=get_error_embed(
                "Не хватает слов! Отправьте больше сообщений и повторите команду."
            )
        )
        return

    if not meme_gen.get_images_count(guild_id):
        await interaction.respond(
            embed=get_error_embed(
                "Не хватает картинок! Отправьте больше картинок и повторите команду."
            )
        )
        return

    message1 = chain.generate_message(random.randint(2, 8), guild_id)
    message2 = chain.generate_message(random.randint(2, 8), guild_id)
    img = meme_gen.get_random_image(guild_id)

    meme = meme_gen.create_meme(message1, message2, img)

    with io.BytesIO() as image_binary:
        meme.save(image_binary, "PNG")
        image_binary.seek(0)

        await interaction.respond(
            file=discord.File(fp=image_binary, filename="meme.png")
        )


@bot.command(
    description="Display statistics",
    description_localizations={"ru": "Показать статистику"},
)
async def stats(interaction: discord.Interaction):
    if not interaction.guild_id:
        return

    guild_id = str(interaction.guild_id)

    words = chain.get_words_count(guild_id)
    links = chain.get_links_count(guild_id)
    images = meme_gen.get_images_count(guild_id)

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
    embed.add_field(name="🔗 Связи", value=f"{links} связей")
    embed.add_field(name="🌅 Картинки", value=f"{images} картинок")

    embed.set_footer(text="В целях безопасности данные периодически сбрасываются.")

    await interaction.response.send_message(embed=embed)


bot.run(os.environ["TOKEN"])
