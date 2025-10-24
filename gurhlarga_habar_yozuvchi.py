import asyncio
from datetime import timedelta, datetime
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from apscheduler.schedulers.asyncio import AsyncIOScheduler

TOKEN = "6726415664:AAGgtOFgkOSVI437iuhTfwGPAfRniM1ETV8"
GROUP_IDS = [-1003143807723]  # 🔹 Dastlabki guruhlar ro‘yxati

bot = Bot(token=TOKEN)
dp = Dispatcher()
scheduler = AsyncIOScheduler()

user_messages = {}
user_selected_groups = {}  # foydalanuvchi tanlagan guruhlar
user_custom_groups = {}  # foydalanuvchi kiritgan yangi guruhlar


# === Start buyrug'i ===
@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    kb = InlineKeyboardBuilder()
    kb.button(text="📨 Xabar yuborish", callback_data="send_msg")
    kb.button(text="📅 Xabarlar jadvali", callback_data="msg_schedule")
    kb.button(text="🔍 Xabar qidirish", callback_data="search_msg")
    kb.adjust(1)
    await message.answer("Quyidagi bo‘limlardan birini tanlang 👇", reply_markup=kb.as_markup())


# === Xabar yuborish ===
@dp.callback_query(F.data == "send_msg")
async def send_msg_handler(callback: types.CallbackQuery):
    kb = InlineKeyboardBuilder()
    kb.button(text="⏰ Xabarni rejalashtirish", callback_data="plan_msg")
    await callback.message.answer("✉️ Xabar yuborish bo‘limi. Quyidagi tugmani tanlang:", reply_markup=kb.as_markup())
    await callback.answer()


# === Rejalashtirish ===
@dp.callback_query(F.data == "plan_msg")
async def plan_msg_handler(callback: types.CallbackQuery):
    await callback.message.answer("📨 Endi yubormoqchi bo‘lgan xabaringizni yozing:")
    user_messages[callback.from_user.id] = {"step": "waiting_for_message"}
    await callback.answer()


# === Foydalanuvchi xabar yozganda ===
@dp.message(F.text)
async def get_message(message: types.Message):
    user_id = message.from_user.id

    # 1️⃣ Agar foydalanuvchi guruh ID yuboryapti
    if user_id in user_custom_groups and user_custom_groups[user_id].get("step") == "waiting_for_group_id":
        group_id_text = message.text.strip()
        if not group_id_text.startswith("-100") or not group_id_text[1:].isdigit():
            await message.answer("⚠️ Noto‘g‘ri format! `-100` bilan boshlanadigan raqam yuboring.")
            return

        group_id = int(group_id_text)
        try:
            await bot.send_message(group_id, "✅ Bot ushbu guruhga xabar yubora oladi!")
            await message.answer("✅ Guruh muvaffaqiyatli qo‘shildi!")
            user_custom_groups[user_id]["group_id"] = group_id
            user_custom_groups[user_id]["step"] = "done"

            if user_id not in user_selected_groups:
                user_selected_groups[user_id] = set()
            user_selected_groups[user_id].add(group_id)
        except Exception as e:
            await message.answer(f"❌ Xato: {e}\n\nBot shu guruhda admin bo‘lishi kerak.")
        return

    # 2️⃣ Oddiy xabar yozish bosqichi
    if user_id in user_messages and user_messages[user_id].get("step") == "waiting_for_message":
        user_messages[user_id]["text"] = message.text
        user_messages[user_id]["step"] = "waiting_for_time"

        kb = InlineKeyboardBuilder()
        for m in [1, 5, 10, 20, 30, 60]:
            kb.button(text=f"{m} daqiqa", callback_data=f"time_{m}")
        kb.button(text="🚀 Bir martalik", callback_data="time_once")
        kb.adjust(2)
        await message.answer("🕒 Qachon yuborilsin?", reply_markup=kb.as_markup())


# === Vaqt tanlaganda ===
@dp.callback_query(F.data.startswith("time_"))
async def set_time_handler(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    data = callback.data
    msg_text = user_messages.get(user_id, {}).get("text")

    if not msg_text:
        await callback.message.answer("⚠️ Avval xabar yuboring.")
        await callback.answer()
        return

    if data == "time_once":
        await bot.send_message(GROUP_IDS[0], f"📢 Yangi xabar:\n\n{msg_text}")
        await callback.message.answer("✅ Xabar yuborildi!")
    else:
        minutes = int(data.split("_")[1])
        send_time = datetime.now() + timedelta(minutes=minutes)
        scheduler.add_job(bot.send_message, "date",
                          run_date=send_time,
                          args=[GROUP_IDS[0], f"📢 Rejalashtirilgan xabar:\n\n{msg_text}"])
        kb = InlineKeyboardBuilder()
        kb.button(text="🔁 Yana rejalashtirish", callback_data="again_plan")
        await callback.message.answer(f"✅ Xabar {minutes} daqiqadan so‘ng yuboriladi.", reply_markup=kb.as_markup())

    await callback.answer()


# === Yana rejalashtirish ===
@dp.callback_query(F.data == "again_plan")
async def again_plan(callback: types.CallbackQuery):
    kb = InlineKeyboardBuilder()
    kb.button(text="📨 Barcha guruhlarga yuborish", callback_data="send_all")
    kb.button(text="🧩 Tanlangan guruhlarga yuborish", callback_data="send_selected")
    kb.button(text="🔙 Orqaga", callback_data="send_msg")
    kb.adjust(1)
    await callback.message.answer("Qayerga yuborilsin?", reply_markup=kb.as_markup())
    await callback.answer()


# === Barcha guruhlarga yuborish ===
@dp.callback_query(F.data == "send_all")
async def send_all_groups(callback: types.CallbackQuery):
    msg = user_messages.get(callback.from_user.id, {}).get("text", "Hech qanday xabar topilmadi.")
    for gid in GROUP_IDS:
        await bot.send_message(gid, f"📢 Barcha guruhlar uchun xabar:\n\n{msg}")
    await callback.message.answer("✅ Barcha guruhlarga yuborildi!")
    await callback.answer()


# === Tanlangan guruhlar tugmasi ===
@dp.callback_query(F.data == "send_selected")
async def send_selected_groups(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    user_selected_groups[user_id] = set()

    kb = InlineKeyboardBuilder()
    for gid in GROUP_IDS:
        chat = await bot.get_chat(gid)
        kb.button(text=f"⬜ {chat.title}", callback_data=f"select_{gid}")
    kb.button(text="➕ Yangi guruh qo‘shish", callback_data="add_group")
    kb.button(text="✅ Tasdiqlash", callback_data="confirm_selection")
    kb.button(text="🔙 Orqaga", callback_data="again_plan")
    kb.adjust(1)

    await callback.message.answer("🧩 Tanlang guruh(lar) yoki yangi qo‘shing:", reply_markup=kb.as_markup())
    await callback.answer()


# === Guruh tanlash belgisini o‘zgartirish ===
@dp.callback_query(F.data.startswith("select_"))
async def toggle_group(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    gid = int(callback.data.split("_")[1])

    if gid in user_selected_groups[user_id]:
        user_selected_groups[user_id].remove(gid)
    else:
        user_selected_groups[user_id].add(gid)

    kb = InlineKeyboardBuilder()
    for gid2 in GROUP_IDS:
        chat = await bot.get_chat(gid2)
        mark = "✅" if gid2 in user_selected_groups[user_id] else "⬜"
        kb.button(text=f"{mark} {chat.title}", callback_data=f"select_{gid2}")
    kb.button(text="➕ Yangi guruh qo‘shish", callback_data="add_group")
    kb.button(text="✅ Tasdiqlash", callback_data="confirm_selection")
    kb.button(text="🔙 Orqaga", callback_data="again_plan")
    kb.adjust(1)

    await callback.message.edit_reply_markup(reply_markup=kb.as_markup())
    await callback.answer()


# === Foydalanuvchi yangi guruh qo‘shmoqchi bo‘lsa ===
@dp.callback_query(F.data == "add_group")
async def add_group(callback: types.CallbackQuery):
    await callback.message.answer("🔢 Guruh ID’sini yuboring (`@userinfobot` orqali topasiz):\nMasalan: `-1001234567890`")
    user_custom_groups[callback.from_user.id] = {"step": "waiting_for_group_id"}
    await callback.answer()


# === Tanlovni tasdiqlaganda ===
@dp.callback_query(F.data == "confirm_selection")
async def confirm_selection(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    selected = user_selected_groups.get(user_id, set())
    msg = user_messages.get(user_id, {}).get("text", "Hech qanday xabar topilmadi.")

    if not selected:
        await callback.message.answer("⚠️ Hech qanday guruh tanlanmadi.")
        await callback.answer()
        return

    for gid in selected:
        await bot.send_message(gid, f"📢 Tanlangan guruhlarga xabar:\n\n{msg}")

    await callback.message.answer(f"✅ {len(selected)} ta guruhga xabar yuborildi!")
    await callback.answer()


# === Botni ishga tushirish ===
async def main():
    scheduler.start()
    print("🤖 Bot ishga tushdi...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
