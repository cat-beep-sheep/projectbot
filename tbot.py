import sqlite3
from datetime import datetime
from aiogram import Bot, Dispatcher, types
from aiogram.types import InputFile
from aiogram.filters import Command

API_TOKEN = "8599233804:AAFwqRyADr6QOo-YZqAlqfaGe3bUjOeetz8"

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

DB_FILE = "database.db"

# Список админов
ADMINS = [8195254467]  # <-- вставьте свои Telegram ID

# Создание таблицы, если её нет
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            nickname TEXT PRIMARY KEY,
            reason TEXT,
            added_at TEXT
        )
    """)
    conn.commit()
    conn.close()

# Проверка ников
def get_user_info(nick: str):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT reason, added_at FROM users WHERE nickname = ?", (nick,))
    result = cursor.fetchone()
    conn.close()
    return result  # None если нет, иначе (reason, added_at)

# Добавление ника
def add_nickname(nick: str, reason: str) -> bool:
    if get_user_info(nick):
        return False  # уже есть
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    added_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("INSERT INTO users (nickname, reason, added_at) VALUES (?, ?, ?)", (nick, reason, added_at))
    conn.commit()
    conn.close()
    return True

# Команда /d Ник
@dp.message(Command(commands=["d"]))
async def send_info(message: types.Message):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.reply("Укажите ник после команды. Пример: /d Ник123")
        return

    nick = args[1]
    info = get_user_info(nick)

    if info:
        reason, added_at = info
        photo = InputFile("dwc.jpg")
        caption = f"Этот аккаунт был занесён в базу DWC за «{reason}».\nДобавлен: {added_at}"
        await message.reply_photo(photo, caption=caption)
    else:
        photo = InputFile("nodwc.jpg")
        caption = "Аккаунт не найден, при сделке советую использовать гарантов."
        await message.reply_photo(photo, caption=caption)

# Команда /add Ник Причина (только для админов)
@dp.message(Command(commands=["add"]))
async def add_nick(message: types.Message):
    if message.from_user.id not in ADMINS:
        await message.reply("❌ У вас нет прав для добавления ников.")
        return

    args = message.text.split(maxsplit=2)
    if len(args) < 3:
        await message.reply("Укажите ник и причину. Пример: /add Ник123 мошенничество")
        return

    nick = args[1]
    reason = args[2]

    if add_nickname(nick, reason):
        await message.reply(f"✅ Ник {nick} успешно добавлен в базу с причиной: {reason}")
    else:
        await message.reply(f"⚠ Ник {nick} уже есть в базе!")

if __name__ == "__main__":
    init_db()
    import asyncio
    asyncio.run(dp.start_polling(bot))