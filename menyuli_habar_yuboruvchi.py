import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery,
)
from aiogram.filters import Command
import datetime
import os

# --- Sozlamalar ---
TOKEN = "6726415664:AAGgtOFgkOSVI437iuhTfwGPAfRniM1ETV8"
GROUP_ID = -1003143807723

bot = Bot(TOKEN)
dp = Dispatcher()

# --- Ma'lumotlar ---
andijon_tumanlari = [
    "Andijon shahar", "Asaka", "Xonobod", "Paxtaobod", "Shahrixon",
    "Jalaquduq", "Baliqchi", "Qo'rg'ontepa", "Izboskan", "Marhamat"
]

toshkent_tumanlari = [
    "Chilonzor", "Yunusobod", "Sergeli", "Bektemir", "Olmazor",
    "Mirzo Ulug'bek", "Shayxontohur", "Yashnobod", "Yakkasaroy", "Mirobod"
]

mashinalar = {
    "Cobalt": {"narx": "50,000", "rating": "4.7"},
    "Nexia 3": {"narx": "45,000", "rating": "4.5"},
    "Gentra": {"narx": "55,000", "rating": "4.8"},
    "Damas": {"narx": "35,000", "rating": "4.3"},
    "Labo": {"narx": "30,000", "rating": "4.2"},
}

user_data = {}


# --- Klaviatura yasovchi funksiya ---
def make_keyboard(stage, data):
    if stage == "viloyat":
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🚕 Toshkent - Andijon", callback_data="viloyat_toshkent_andijon")],
            [InlineKeyboardButton(text="🚕 Andijon - Toshkent", callback_data="viloyat_andijon_toshkent")]
        ])

    elif stage == "qayerdan":
        if data.get('yonalish') == "toshkent_andijon":
            shaharlar = toshkent_tumanlari
        else:
            shaharlar = andijon_tumanlari

        keyboard = []
        for i in range(0, len(shaharlar), 2):
            row = []
            for j in range(2):
                if i + j < len(shaharlar):
                    row.append(InlineKeyboardButton(
                        text=shaharlar[i + j],
                        callback_data=f"qayerdan_{shaharlar[i + j]}"
                    ))
            keyboard.append(row)
        return InlineKeyboardMarkup(inline_keyboard=keyboard)

    elif stage == "qayerga":
        if data.get('yonalish') == "toshkent_andijon":
            shaharlar = andijon_tumanlari
        else:
            shaharlar = toshkent_tumanlari

        keyboard = []
        for i in range(0, len(shaharlar), 2):
            row = []
            for j in range(2):
                if i + j < len(shaharlar):
                    row.append(InlineKeyboardButton(
                        text=shaharlar[i + j],
                        callback_data=f"qayerga_{shaharlar[i + j]}"
                    ))
            keyboard.append(row)
        return InlineKeyboardMarkup(inline_keyboard=keyboard)

    elif stage == "odam_soni":
        return InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="1 👤", callback_data="odam_1"),
            InlineKeyboardButton(text="2 👥", callback_data="odam_2"),
            InlineKeyboardButton(text="3 👥", callback_data="odam_3"),
            InlineKeyboardButton(text="4+ 👥", callback_data="odam_4"),
        ]])

    elif stage == "yetkazish":
        return InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="✅ Ha, kerak", callback_data="yetkazish_ha"),
            InlineKeyboardButton(text="❌ Yo'q", callback_data="yetkazish_yoq"),
        ]])

    elif stage == "mashina":
        keyboard = []
        for mashina in mashinalar.keys():
            keyboard.append([
                InlineKeyboardButton(
                    text=f"{mashina} ⭐ {mashinalar[mashina]['rating']} | {mashinalar[mashina]['narx']} so'm",
                    callback_data=f"mashina_{mashina}"
                )
            ])
        return InlineKeyboardMarkup(inline_keyboard=keyboard)

    elif stage == "tasdiq":
        return InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="🚗 Buyurtma berish", callback_data="buyurtma_ber")
        ]])


# --- HTML-style matn yasash ---
def make_order_text(data, step=""):
    current_time = datetime.datetime.now().strftime("%d.%m.%Y | %H:%M")

    base_text = (
        f"<b>🚕 Toshkent - Andijon Taksi</b>\n"
        f"<i>Tez va ishonchli yetkazib berish xizmati</i>\n"
        f"────────────────\n"
    )

    if data.get('qayerdan'):
        base_text += f"📍 <b>Qayerdan:</b> {data['qayerdan']}\n"
    if data.get('qayerga'):
        base_text += f"📍 <b>Qayerga:</b> {data['qayerga']}\n"
    if data.get('odam_soni'):
        base_text += f"👥 <b>Odam soni:</b> {data['odam_soni']}\n"
    if data.get('yetkazish'):
        base_text += f"📦 <b>Yetkazish:</b> {data['yetkazish']}\n"
    if data.get('mashina'):
        mashina_info = mashinalar[data['mashina']]
        base_text += f"🚗 <b>Mashina:</b> {data['mashina']}\n"
        base_text += f"💰 <b>Narx:</b> {mashina_info['narx']} so'm\n"
        base_text += f"⭐ <b>Reyting:</b> {mashina_info['rating']}\n"

    base_text += f"────────────────\n"
    base_text += f"<code>{current_time}</code>\n"

    if step == "viloyat":
        base_text += "\n<b>🗺 Yo'nalishni tanlang:</b>"
    elif step == "qayerdan":
        base_text += "\n<b>📍 Qayerdan ketasiz?</b>"
    elif step == "qayerga":
        base_text += "\n<b>🎯 Qayerga borasiz?</b>"
    elif step == "odam_soni":
        base_text += "\n<b>👥 Nechta odam bor?</b>"
    elif step == "yetkazish":
        base_text += "\n<b>📦 Yuk yetkazish kerakmi?</b>"
    elif step == "mashina":
        base_text += "\n<b>🚗 Mashina tanlang:</b>"
    elif step == "tasdiq":
        base_text += "\n<b>✅ Buyurtmani tasdiqlaysizmi?</b>"

    return base_text


# --- Start komandasi ---
@dp.message(Command("start"))
async def start(msg: types.Message):
    user_data[msg.from_user.id] = {
        "ism": msg.from_user.full_name,
        "username": msg.from_user.username
    }

    kb = make_keyboard("viloyat", user_data[msg.from_user.id])

    start_text = (
        f"<b>🚕 Toshkent - Andijon Taksi</b>\n"
        f"<i>Tez va ishonchli yetkazib berish xizmati</i>\n"
        f"────────────────\n"
        f"👤 <b>{msg.from_user.full_name}</b> | /start\n\n"
        f"📍 <b>Yo'nalishda odam, pochta, yuk tashish xizmati</b>\n"
        f"  - Taksi chaqirish\n"
        f"  - Yuk tashish\n"
        f"  - Guruh safarlari\n"
        f"────────────────\n"
        f"<code>{datetime.datetime.now().strftime('%d.%m.%Y | %H:%M')}</code>\n\n"
        f"<b>🗺 Yo'nalishni tanlang:</b>"
    )

    # Rasm o'rniga oddiy xabar yuboramiz
    await msg.answer(
        text=start_text,
        parse_mode="HTML",
        reply_markup=kb,
    )


# --- Yo'nalish tanlash ---
@dp.callback_query(F.data.startswith("viloyat_"))
async def tanla_viloyat(callback: CallbackQuery):
    yonalish = callback.data.split("_")[1]
    user_data[callback.from_user.id]["yonalish"] = yonalish

    kb = make_keyboard("qayerdan", user_data[callback.from_user.id])
    text = make_order_text(user_data[callback.from_user.id], "qayerdan")

    await callback.message.edit_text(
        text=text,
        parse_mode="HTML",
        reply_markup=kb,
    )


# --- Qayerdan tanlash ---
@dp.callback_query(F.data.startswith("qayerdan_"))
async def tanla_qayerdan(callback: CallbackQuery):
    qayerdan = callback.data.split("_")[1]
    user_data[callback.from_user.id]["qayerdan"] = qayerdan

    kb = make_keyboard("qayerga", user_data[callback.from_user.id])
    text = make_order_text(user_data[callback.from_user.id], "qayerga")

    await callback.message.edit_text(
        text=text,
        parse_mode="HTML",
        reply_markup=kb,
    )


# --- Qayerga tanlash ---
@dp.callback_query(F.data.startswith("qayerga_"))
async def tanla_qayerga(callback: CallbackQuery):
    qayerga = callback.data.split("_")[1]
    user_data[callback.from_user.id]["qayerga"] = qayerga

    kb = make_keyboard("odam_soni", user_data[callback.from_user.id])
    text = make_order_text(user_data[callback.from_user.id], "odam_soni")

    await callback.message.edit_text(
        text=text,
        parse_mode="HTML",
        reply_markup=kb,
    )


# --- Odam soni tanlash ---
@dp.callback_query(F.data.startswith("odam_"))
async def tanla_odam(callback: CallbackQuery):
    odam_soni = callback.data.split("_")[1]
    user_data[callback.from_user.id]["odam_soni"] = f"{odam_soni} kishi"

    kb = make_keyboard("yetkazish", user_data[callback.from_user.id])
    text = make_order_text(user_data[callback.from_user.id], "yetkazish")

    await callback.message.edit_text(
        text=text,
        parse_mode="HTML",
        reply_markup=kb,
    )


# --- Yetkazish tanlash ---
@dp.callback_query(F.data.startswith("yetkazish_"))
async def tanla_yetkazish(callback: CallbackQuery):
    yetkazish = callback.data.split("_")[1]
    user_data[callback.from_user.id]["yetkazish"] = "Ha" if yetkazish == "ha" else "Yo'q"

    kb = make_keyboard("mashina", user_data[callback.from_user.id])
    text = make_order_text(user_data[callback.from_user.id], "mashina")

    await callback.message.edit_text(
        text=text,
        parse_mode="HTML",
        reply_markup=kb,
    )


# --- Mashina tanlash ---
@dp.callback_query(F.data.startswith("mashina_"))
async def tanla_mashina(callback: CallbackQuery):
    mashina_nomi = callback.data.split("_")[1]
    user_data[callback.from_user.id]["mashina"] = mashina_nomi

    kb = make_keyboard("tasdiq", user_data[callback.from_user.id])
    text = make_order_text(user_data[callback.from_user.id], "tasdiq")

    await callback.message.edit_text(
        text=text,
        parse_mode="HTML",
        reply_markup=kb,
    )


# --- Buyurtma berish ---
@dp.callback_query(F.data == "buyurtma_ber")
async def buyurtma_ber(callback: CallbackQuery):
    data = user_data.get(callback.from_user.id)
    if not data:
        await callback.answer("Xatolik: /start buyrug'idan boshlang!", show_alert=True)
        return

    # Gruhga yuborish
    order_text = (
        f"🚕 <b>YANGI BUYURTMA!</b>\n"
        f"────────────────\n"
        f"📍 <b>Yo'nalish:</b> {data['qayerdan']} → {data['qayerga']}\n"
        f"👥 <b>Odam soni:</b> {data['odam_soni']}\n"
        f"📦 <b>Yuk yetkazish:</b> {data['yetkazish']}\n"
        f"🚗 <b>Mashina:</b> {data['mashina']}\n"
        f"💰 <b>Narx:</b> {mashinalar[data['mashina']]['narx']} so'm\n"
        f"👤 <b>Mijoz:</b> {data['ism']}\n"
        f"📱 <b>Username:</b> @{data.get('username', 'yoq')}\n"
        f"⏰ <b>Vaqt:</b> {datetime.datetime.now().strftime('%d.%m.%Y %H:%M')}\n"
        f"────────────────"
    )

    try:
        await bot.send_message(GROUP_ID, order_text, parse_mode="HTML")
    except Exception as e:
        print(f"Guruhga yuborishda xato: {e}")

    # Foydalanuvchiga tasdiq
    confirm_text = (
        f"✅ <b>Buyurtmangiz qabul qilindi!</b>\n"
        f"────────────────\n"
        f"📍 <b>Yo'nalish:</b> {data['qayerdan']} → {data['qayerga']}\n"
        f"🚗 <b>Mashina:</b> {data['mashina']}\n"
        f"💰 <b>Narx:</b> {mashinalar[data['mashina']]['narx']} so'm\n\n"
        f"⏳ <i>Tez orada haydovchi siz bilan bog'lanadi...</i>\n"
        f"────────────────\n"
        f"<code>{datetime.datetime.now().strftime('%d.%m.%Y | %H:%M')}</code>"
    )

    await callback.message.edit_text(
        text=confirm_text,
        parse_mode="HTML"
    )

    await callback.answer("✅ Buyurtmangiz yuborildi!", show_alert=True)


# --- Xatolarni qayta ishlash ---
@dp.callback_query()
async def handle_unknown_callback(callback: CallbackQuery):
    await callback.answer("⚠️ Bu tugma ishlamayapti. /start ni bosing")


# --- Ishga tushirish ---
async def main():
    print("Bot ishga tushdi...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())