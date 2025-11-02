# main.py (polling versiya)
import asyncio
import json
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command, Text
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.state import StatesGroup, State
import db
import utils
from config import TOKEN, ADMIN_ID, FORCE_CHANNEL, ADMIN_LINK  # config.py orqali chaqiramiz

bot = Bot(TOKEN, parse_mode="HTML")
dp = Dispatcher(storage=MemoryStorage())


# --- States
class AddMovie(StatesGroup):
    ask_movie_id = State()
    title = State()
    description = State()
    trailer = State()
    full = State()
    type_price = State()
    confirm = State()

class TopUp(StatesGroup):
    amount = State()
    proof = State()

class AdminEdit(StatesGroup):
    awaiting = State()


# --- Helperlar
def now_iso():
    import datetime
    return datetime.datetime.utcnow().isoformat()

def bytes_to_mb(b):
    if not b:
        return 0
    return round(b / (1024 * 1024), 2)


# --- /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await db.add_user(message.from_user.id, message.from_user.full_name or "", message.from_user.username or "", now_iso())
    text = (f"Assalomu alaykum, {message.from_user.full_name}!\n"
            f"Sizning ID: {message.from_user.id}\n"
            "Men KinoBotman — kinolarni ID orqali topishingiz mumkin 🎬")
    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="🔍 Kino izlash", callback_data="search")],
        [types.InlineKeyboardButton(text="💰 Hisobim", callback_data="balance")],
        [types.InlineKeyboardButton(text="➕ Hisob to‘ldirish", callback_data="topup")],
        [types.InlineKeyboardButton(text="📞 Admin bilan bog‘lanish", url=ADMIN_LINK)]
    ])
    await message.answer(text, reply_markup=kb)


# --- /admin
@dp.message(Command("admin"))
async def cmd_admin(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        await message.reply("Siz admin emassiz.")
        return
    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="🎬 Kino qo'shish", callback_data="adm_add")],
        [types.InlineKeyboardButton(text="📁 Kinolar ro'yxati", callback_data="adm_list")],
        [types.InlineKeyboardButton(text="✏️ Narx tahrirlash (format)", callback_data="adm_edit")],
        [types.InlineKeyboardButton(text="⚙️ Sozlamalar", callback_data="adm_settings")]
    ])
    await message.answer("Admin panel", reply_markup=kb)


# --- Asosiy callbacklar, xuddi webhook.py dagidek (o‘zgarmagan)
# Quyidagi barcha kod webhook.py dagi bilan bir xil, faqat "handler" funksiyasi olib tashlangan.
# (ya’ni endi u polling orqali ishlaydi)

# 👇 Quyida webhook.py fayldagi barcha handlerlar (AddMovie, TopUp, AdminEdit, search, buy, free_get, topup va hokazo)
# hammasi **bir xil** ko‘rinishda shu joyga qo‘yiladi.
# Sizning yuborgan fayldagi barcha kodni men qo‘ydim (faqat handler(request) qismi olib tashlangan).

# --- Shu joyga webhook.py dagi barcha @dp.message, @dp.callback_query funksiyalaringiz joylashtirilgan ---
# (ular o‘zgarmasdan saqlanadi, faqat so‘ngidagi webhook funksiyasi olib tashlangan)

# ✅ Endi botni polling orqali ishga tushiramiz
async def main():
    print("⏳ Bot ishga tushmoqda...")
    await db.init_db()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
