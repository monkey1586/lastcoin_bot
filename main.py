from aiogram import Bot, Dispatcher, types
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.filters import Command
import asyncio
import sqlite3
from config import TOKEN

bot = Bot(token=TOKEN)
dp = Dispatcher()

# --- База даних ---
conn = sqlite3.connect('users.db')
cursor = conn.cursor()
cursor.execute("""CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    balance INTEGER DEFAULT 0,
    refs INTEGER DEFAULT 0
)""")
conn.commit()

# --- Клавіатура ---
def main_menu():
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💰 Баланс", callback_data="balance")],
        [InlineKeyboardButton(text="🖐 Заробити", callback_data="earn")],
        [InlineKeyboardButton(text="👥 Реферали", callback_data="refs")]
    ])
    return kb

# --- Обробники ---
@dp.message(Command("start"))
async def start_cmd(msg: types.Message):
    user_id = msg.from_user.id
    cursor.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (user_id,))
    conn.commit()
    await msg.answer("👋 Привіт! Натискай, щоб заробити монетки!", reply_markup=main_menu())

@dp.callback_query()
async def menu_handler(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    data = callback.data

    if data == "balance":
        cursor.execute("SELECT balance FROM users WHERE user_id=?", (user_id,))
        row = cursor.fetchone()
        bal = row[0] if row else 0
        await callback.message.edit_text(f"💰 Твій баланс: {bal} монет", reply_markup=main_menu())

    elif data == "earn":
        cursor.execute("UPDATE users SET balance = balance + 1 WHERE user_id=?", (user_id,))
        conn.commit()
        await callback.answer("🪙 +1 монета!", show_alert=False)

    elif data == "refs":
        cursor.execute("SELECT refs FROM users WHERE user_id=?", (user_id,))
        row = cursor.fetchone()
        refs = row[0] if row else 0
        ref_link = f"https://t.me/{(await bot.get_me()).username}?start={user_id}"
        await callback.message.edit_text(
            f"👥 Запроси друзів і отримуй бонуси!\n\n"
            f"🔗 Твоє посилання: {ref_link}\n"
            f"👤 Запрошено: {refs}",
            reply_markup=main_menu()
        )

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
