from discord import Color, Embed


def get_error_embed(description: str):
    return Embed(
        title="Ошибка",
        description=description,
        color=Color.red(),
    )


not_enough_words_embed = get_error_embed(
    "Не хватает слов! Отправьте больше сообщений и повторите команду."
)

not_enough_images_embed = get_error_embed(
    "Не хватает картинок! Отправьте больше картинок и повторите команду."
)
