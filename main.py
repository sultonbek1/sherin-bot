import asyncio
import sqlite3
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import ContextTypes

TOKEN = "8736439872:AAHBpmeyfUHJJC_eljQ7HpNte_VFkrB8wsM"
ADMIN_ID = 7280349212

bot = Bot(token=TOKEN)
dp = Dispatcher()

def init_db():
    conn = sqlite3.connect("shop.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price TEXT NOT NULL,
            photo_id TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def add_product(name, price, photo_id):
    conn = sqlite3.connect("shop.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO products (name, price, photo_id) VALUES (?, ?, ?)", (name, price, photo_id))
    conn.commit()
    conn.close()

def get_all_products():
    conn = sqlite3.connect("shop.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    conn.close()
    return products

class AdminStates(StatesGroup):
    waiting_for_name = State()
    waiting_for_price = State()
    waiting_for_photo = State()

def get_main_keyboard(user_id):
    buttons = [[KeyboardButton(text="🛍 Mahsulotlar katalogi")]]
    if user_id == ADMIN_ID:
        buttons.append([KeyboardButton(text="➕ Yangi mahsulot qo'shish")])
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)

@dp.message(F.text == "/start")
async def start_cmd(message: Message):
    init_db()
    await message.answer(
        f"Assalomu alaykum! Do'konimizga xush kelibsiz.",
        reply_markup=get_main_keyboard(message.from_user.id)
    )

@dp.message(F.text == "🛍 Mahsulotlar katalogi")
async def show_catalog(message: Message):
    products = get_all_products()
    if not products:
        await message.answer("Hozircha mahsulotlar mavjud emas.")
        return
    
    for prod in products:
        p_id, name, price, photo_id = prod
        caption = f"📦 *Mahsulot:* {name}\n💰 *Narxi:* {price}"
        try:
            await message.answer_photo(photo=photo_id, caption=caption, parse_mode="Markdown")
        except Exception as e:
            await message.answer(f"Xatolik: {name} rasmini yuklab bo'lmadi.")

@dp.message(F.text == "➕ Yangi mahsulot qo'shish", F.from_user.id == ADMIN_ID)
async def admin_add_product(message: Message, state: ContextTypes):
    await message.answer("Mahsulot nomini kiriting:")
    await state.set_state(AdminStates.waiting_for_name)

@dp.message(AdminStates.waiting_for_name)
async def process_name(message: Message, state: ContextTypes):
    await state.update_data(name=message.text)
    await message.answer("Mahsulot narxini kiriting:")
    await state.set_state(AdminStates.waiting_for_price)

@dp.message(AdminStates.waiting_for_price)
async def process_price(message: Message, state: ContextTypes):
    await state.update_data(price=message.text)
    await message.answer("Endi mahsulot rasmini yuboring:")
    await state.set_state(AdminStates.waiting_for_photo)

@dp.message(AdminStates.waiting_for_photo, F.photo)
async def process_photo(message: Message, state: ContextTypes):
    photo_id = message.photo[-1].file_id
    data = await state.get_data()
    
    add_product(data['name'], data['price'], photo_id)
    await message.answer("🎉 Mahsulot muvaffaqiyatli katalogga qo'shildi!", reply_markup=get_main_keyboard(message.from_user.id))
    await state.clear()

async def main():
    print("Bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
