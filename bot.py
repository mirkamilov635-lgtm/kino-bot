import json
from telegram import (
    Update,
    ReplyKeyboardMarkup,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# ====== НАСТРОЙКИ ======
TOKEN = "8588194727:AAEBHd1Ip7AiWVtDgnXKBL3-lPQNIgxfJlo"
ADMIN_ID = 8518489868  # <-- ТВОЙ Telegram ID

# ====== ЗАГРУЗКА ФИЛЬМОВ ======
def load_movies():
    try:
        with open("movies.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def save_movies(data):
    with open("movies.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

movies = load_movies()

# ====== КНОПКИ ======
main_keyboard = ReplyKeyboardMarkup(
    [
        ["🎬 Получить фильм"],
        ["➕ Добавить фильм"],
        ["ℹ Помощь"],
    ],
    resize_keyboard=True,
)

# ====== /start ======
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Добро пожаловать!\nВведи код фильма.",
        reply_markup=main_keyboard,
    )

# ====== ПОМОЩЬ ======
async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📌 Как пользоваться ботом:\n"
        "1️⃣ Введите код фильма\n"
        "2️⃣ Получите видео и описание\n\n"
        "➕ Добавлять фильмы может только админ"
    )

# ====== ДОБАВЛЕНИЕ ФИЛЬМА (АДМИН) ======
async def add_movie(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ Нет доступа")
        return

    context.user_data.clear()
    context.user_data["step"] = "code"
    await update.message.reply_text("🔢 Введи КОД фильма")

# ====== ОБРАБОТКА СООБЩЕНИЙ ======
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    # КНОПКИ
    if text == "🎬 Получить фильм":
        await update.message.reply_text("🔢 Введи код фильма")
        return

    if text == "➕ Добавить фильм":
        await add_movie(update, context)
        return

    if text == "ℹ Помощь":
        await help_cmd(update, context)
        return

    # ====== ДОБАВЛЕНИЕ ФИЛЬМА ПО ШАГАМ ======
    if "step" in context.user_data:
        step = context.user_data["step"]

        if step == "code":
            context.user_data["code"] = text
            context.user_data["step"] = "title"
            await update.message.reply_text("🎬 Название фильма")
            return

        if step == "title":
            context.user_data["title"] = text
            context.user_data["step"] = "genre"
            await update.message.reply_text("🎭 Жанр")
            return

        if step == "genre":
            context.user_data["genre"] = text
            context.user_data["step"] = "rating"
            await update.message.reply_text("⭐ Рейтинг")
            return

        if step == "rating":
            context.user_data["rating"] = text
            context.user_data["step"] = "link"
            await update.message.reply_text("🔗 Ссылка на полный просмотр")
            return

        if step == "link":
            context.user_data["link"] = text
            context.user_data["step"] = "video"
            await update.message.reply_text("📹 Отправь видео (трейлер)")
            return

    # ====== ПРИЁМ ВИДЕО ======
    if update.message.video and context.user_data.get("step") == "video":
        code = context.user_data["code"]

        movies[code] = {
            "title": context.user_data["title"],
            "genre": context.user_data["genre"],
            "rating": context.user_data["rating"],
            "link": context.user_data["link"],
            "video": update.message.video.file_id,
        }

        save_movies(movies)
        context.user_data.clear()

        await update.message.reply_text("✅ Фильм добавлен!")
        return

    # ====== ПОЛУЧЕНИЕ ФИЛЬМА ======
    if text in movies:
        m = movies[text]

        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("▶ Смотреть полностью", url=m["link"])]
        ])

        await update.message.reply_video(
            video=m["video"],
            caption=(
                f"🎬 {m['title']}\n"
                f"🎭 Жанр: {m['genre']}\n"
                f"⭐ Рейтинг: {m['rating']}"
            ),
            reply_markup=keyboard,
        )
    else:
        await update.message.reply_text("❌ Код не найден")

# ====== ЗАПУСК ======
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.ALL, handle_message))

    print("✅ Бот запущен")
    app.run_polling()

if __name__ == "__main__":
    main()