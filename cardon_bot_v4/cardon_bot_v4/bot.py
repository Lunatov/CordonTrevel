#!/usr/bin/env python3
"""
Cardon Travel Bot v4
pip install python-telegram-bot==20.7
python bot.py
"""

import logging
import asyncio
from telegram import (
    Update, ReplyKeyboardMarkup, ReplyKeyboardRemove, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    ConversationHandler, CallbackQueryHandler,
    ContextTypes, filters
)

import config
import database as db
import roles as R

logging.basicConfig(format="%(asctime)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────
# Состояния диалога
# ──────────────────────────────────────────────
(LANG, ROUTE_FROM, ROUTE_TO, DATE, TIME, PASSENGERS, ANIMALS,
 PICKUP_CHOICE, PHONE, REVIEW, EDIT_CHOOSE, EDIT_VALUE,
 BROADCAST_TEXT, ADD_ROLE_ID, ADD_ROLE_TYPE, REMOVE_ROLE_ID) = range(16)

# ──────────────────────────────────────────────
# Переводы
# ──────────────────────────────────────────────
T = {
    "uk": {
        "welcome":      "👋 Привіт, {name}! Ласкаво просимо до *Cardon Travel*!\nВиконуємо поїздки з Одеської області до Кишинева та по дорозі.",
        "ask_from":     "📍 *Звідки їдете?*\nНапишіть місто або адресу:",
        "ask_to":       "📍 *Куди їдете?*\nНапишіть місто або адресу:",
        "ask_date":     "📅 *Дата поїздки?*\nНаприклад: *15.06.2025* або *завтра*",
        "ask_time":     "🕐 *Бажаний час відправлення?*\nНапишіть, наприклад: *08:00*",
        "ask_pass":     "👥 *Кількість пасажирів?*",
        "ask_animals":  "🐾 *Будете з тваринами?*",
        "yes":          "🐾 Так, є тварини",
        "no":           "✅ Немає тварин",
        "ask_pickup":   "🏠 *Де вас забрати?*",
        "send_loc":     "📍 Надіслати моє місцезнаходження",
        "write_addr":   "✏️ Написати адресу",
        "ask_addr":     "✏️ Напишіть адресу в чаті:",
        "ask_phone":    "📞 *Ваш номер телефону?*\nМи передзвонимо для підтвердження.",
        "review_title": "✅ *Перевірте вашу заявку:*",
        "btn_send":     "✅ Відправити заявку",
        "btn_edit":     "✏️ Змінити",
        "btn_cancel":   "❌ Скасувати",
        "order_sent":   "🎉 *Дякуємо, {name}!*\n\nВаша заявка *#{id}* прийнята!\nМи незабаром передзвонимо на номер *{phone}* для підтвердження.\n\n*Cardon Travel* — завжди поруч! 🚗",
        "btn_new":      "🚗 Зробити ще одне замовлення",
        "cancelled":    "❌ Заявку скасовано.",
        "edit_choose":  "✏️ *Що змінити?* Оберіть пункт:",
        "edit_from":    "📍 Звідки",
        "edit_to":      "📍 Куди",
        "edit_date":    "📅 Дата",
        "edit_time":    "🕐 Час",
        "edit_pass":    "👥 Пасажири",
        "edit_animals": "🐾 Тварини",
        "edit_pickup":  "🏠 Місце посадки",
        "edit_phone":   "📞 Телефон",
        "back_review":  "◀️ Назад",
        "new_value":    "✏️ Введіть нове значення:",
        "pass_opts":    ["1", "2", "3", "4"],
        "order_taken":  "✅ Вашу заявку *#{id}* взяв у роботу наш співробітник. Очікуйте!",
        "order_done":   "🎉 Вашу заявку *#{id}* виконано! Дякуємо, що обрали Cardon Travel!",
        "order_rejected": "❌ На жаль, заявку *#{id}* скасовано. Зверніться до нас для уточнення.",
    },
    "ro": {
        "welcome":      "👋 Salut, {name}! Bine ați venit la *Cardon Travel*!\nEfectuăm curse din regiunea Odesa spre Chișinău și pe parcurs.",
        "ask_from":     "📍 *De unde plecați?*\nScrieti orașul sau adresa:",
        "ask_to":       "📍 *Unde mergeți?*\nScrieti orașul sau adresa:",
        "ask_date":     "📅 *Data călătoriei?*\nDe exemplu: *15.06.2025* sau *mâine*",
        "ask_time":     "🕐 *Ora dorită de plecare?*\nScrieți, de exemplu: *08:00*",
        "ask_pass":     "👥 *Numărul de pasageri?*",
        "ask_animals":  "🐾 *Veți călători cu animale?*",
        "yes":          "🐾 Da, am animale",
        "no":           "✅ Fără animale",
        "ask_pickup":   "🏠 *De unde să vă luăm?*",
        "send_loc":     "📍 Trimite locația mea",
        "write_addr":   "✏️ Scrie adresa",
        "ask_addr":     "✏️ Scrieți adresa în chat:",
        "ask_phone":    "📞 *Numărul dvs. de telefon?*\nVă vom suna pentru confirmare.",
        "review_title": "✅ *Verificați cererea dvs.:*",
        "btn_send":     "✅ Trimite cererea",
        "btn_edit":     "✏️ Modifică",
        "btn_cancel":   "❌ Anulează",
        "order_sent":   "🎉 *Mulțumim, {name}!*\n\nCererea dvs. *#{id}* a fost primită!\nVă vom suna în curând la *{phone}* pentru confirmare.\n\n*Cardon Travel* — mereu alături! 🚗",
        "btn_new":      "🚗 Faceți o altă comandă",
        "cancelled":    "❌ Cererea a fost anulată.",
        "edit_choose":  "✏️ *Ce doriți să modificați?*",
        "edit_from":    "📍 De unde",
        "edit_to":      "📍 Unde",
        "edit_date":    "📅 Data",
        "edit_time":    "🕐 Ora",
        "edit_pass":    "👥 Pasageri",
        "edit_animals": "🐾 Animale",
        "edit_pickup":  "🏠 Loc de îmbarcare",
        "edit_phone":   "📞 Telefon",
        "back_review":  "◀️ Înapoi",
        "new_value":    "✏️ Introduceți noua valoare:",
        "pass_opts":    ["1", "2", "3", "4"],
        "order_taken":  "✅ Cererea dvs. *#{id}* a fost preluată de un angajat. Așteptați!",
        "order_done":   "🎉 Cererea dvs. *#{id}* a fost finalizată! Vă mulțumim că ați ales Cardon Travel!",
        "order_rejected": "❌ Din păcate, cererea *#{id}* a fost anulată. Contactați-ne pentru detalii.",
    },
    "en": {
        "welcome":      "👋 Hello, {name}! Welcome to *Cardon Travel*!\nWe provide trips from the Odessa region to Chisinau and along the way.",
        "ask_from":     "📍 *Where are you departing from?*\nType your city or address:",
        "ask_to":       "📍 *Where are you going?*\nType your city or address:",
        "ask_date":     "📅 *Travel date?*\nFor example: *15.06.2025* or *tomorrow*",
        "ask_time":     "🕐 *Preferred departure time?*\nType, for example: *08:00*",
        "ask_pass":     "👥 *Number of passengers?*",
        "ask_animals":  "🐾 *Will you travel with animals?*",
        "yes":          "🐾 Yes, I have animals",
        "no":           "✅ No animals",
        "ask_pickup":   "🏠 *Where should we pick you up?*",
        "send_loc":     "📍 Send my location",
        "write_addr":   "✏️ Type address",
        "ask_addr":     "✏️ Type your address in the chat:",
        "ask_phone":    "📞 *Your phone number?*\nWe will call you to confirm.",
        "review_title": "✅ *Review your request:*",
        "btn_send":     "✅ Submit request",
        "btn_edit":     "✏️ Edit",
        "btn_cancel":   "❌ Cancel",
        "order_sent":   "🎉 *Thank you, {name}!*\n\nYour request *#{id}* has been accepted!\nWe will call you shortly at *{phone}* to confirm.\n\n*Cardon Travel* — always here for you! 🚗",
        "btn_new":      "🚗 Make another order",
        "cancelled":    "❌ Request cancelled.",
        "edit_choose":  "✏️ *What would you like to edit?*",
        "edit_from":    "📍 From",
        "edit_to":      "📍 To",
        "edit_date":    "📅 Date",
        "edit_time":    "🕐 Time",
        "edit_pass":    "👥 Passengers",
        "edit_animals": "🐾 Animals",
        "edit_pickup":  "🏠 Pickup location",
        "edit_phone":   "📞 Phone",
        "back_review":  "◀️ Back",
        "new_value":    "✏️ Enter new value:",
        "pass_opts":    ["1", "2", "3", "4"],
        "order_taken":  "✅ Your request *#{id}* has been picked up by our staff. Please wait!",
        "order_done":   "🎉 Your request *#{id}* is complete! Thank you for choosing Cardon Travel!",
        "order_rejected": "❌ Unfortunately, request *#{id}* was cancelled. Please contact us for details.",
    },
}

def tr(ctx, key):
    lang = ctx.user_data.get("lang", "en")
    return T[lang].get(key, key)

# ──────────────────────────────────────────────
# Форматирование
# ──────────────────────────────────────────────
def format_review(d, lang):
    tl = T[lang]
    return (
        f"{tl['review_title']}\n\n"
        f"{tl['edit_from']}: *{d.get('route_from', '—')}*\n"
        f"{tl['edit_to']}: *{d.get('route_to', '—')}*\n"
        f"{tl['edit_date']}: *{d.get('date', '—')}*\n"
        f"{tl['edit_time']}: *{d.get('time', '—')}*\n"
        f"{tl['edit_pass']}: *{d.get('passengers', '—')}*\n"
        f"{tl['edit_animals']}: *{d.get('animals', '—')}*\n"
        f"{tl['edit_pickup']}: *{d.get('pickup', '—')}*\n"
        f"{tl['edit_phone']}: *{d.get('phone', '—')}*"
    )

def format_order_card(o):
    status_emoji = {"новый": "🆕", "принят": "✅", "выполнен": "🏁", "отменён": "❌"}.get(o[12], "⏳")
    return (
        f"{status_emoji} *Заказ #{o[0]}*\n"
        f"📍 {o[4]} → {o[5]}\n"
        f"📅 {o[6]} {o[7]} | 👥 {o[8]}\n"
        f"🐾 {o[9]} | 🏠 {o[10]}\n"
        f"📞 {o[11]}\n"
        f"🌍 {o[3]} | Статус: {o[12]}\n"
        f"🕒 {o[14]}"
    )

def format_admin_notify(d, order_id):
    return (
        f"🚗 *Новый заказ #{order_id} — Cardon Travel*\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"📍 Откуда: {d['route_from']}\n"
        f"📍 Куда: {d['route_to']}\n"
        f"📅 Дата: {d['date']}\n"
        f"🕐 Время: {d['time']}\n"
        f"👥 Пассажиры: {d['passengers']}\n"
        f"🐾 Животные: {d['animals']}\n"
        f"🏠 Посадка: {d['pickup']}\n"
        f"📞 Телефон: {d['phone']}\n"
        f"🌍 Язык: {d.get('lang', '?')}\n"
        f"━━━━━━━━━━━━━━━━━━━━"
    )

# ──────────────────────────────────────────────
# Inline кнопки для заказа (для воркеров/админов)
# ──────────────────────────────────────────────
def order_inline_kb(order_id):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Взять", callback_data=f"take_{order_id}"),
            InlineKeyboardButton("❌ Отклонить", callback_data=f"reject_{order_id}"),
        ]
    ])

def taken_inline_kb(order_id):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🏁 Выполнен", callback_data=f"done_{order_id}")]
    ])

# ──────────────────────────────────────────────
# Утилита — показ заявки
# ──────────────────────────────────────────────
async def show_review(update, ctx):
    lang = ctx.user_data.get("lang", "en")
    tl = T[lang]
    text = format_review(ctx.user_data, lang)
    kb = [[tl["btn_send"]], [tl["btn_edit"]], [tl["btn_cancel"]]]
    await update.message.reply_text(
        text, parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True)
    )
    return REVIEW

# ──────────────────────────────────────────────
# Главное меню для персонала
# ──────────────────────────────────────────────
def staff_main_menu(user_id):
    buttons = [["📋 Новые заказы", "🔧 Мои заказы"]]
    if R.is_admin(user_id):
        buttons.append(["📊 Статистика", "📢 Рассылка"])
        buttons.append(["👥 Управление ролями", "🗑 Очистить заказы"])
    return ReplyKeyboardMarkup(buttons, resize_keyboard=True)

# ──────────────────────────────────────────────
# /start
# ──────────────────────────────────────────────
async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    db.upsert_user(user.id, user.username or "", user.first_name or "", ctx.user_data.get("lang", ""))

    # Если это персонал — открываем панель
    if R.is_worker(user.id):
        await update.message.reply_text(
            f"{R.role_label(user.id)} *{user.first_name}*, добро пожаловать в панель!\n"
            f"Выберите действие:",
            parse_mode="Markdown",
            reply_markup=staff_main_menu(user.id)
        )
        return ConversationHandler.END

    ctx.user_data.clear()
    kb = [
        [KeyboardButton("🇺🇦 Українська")],
        [KeyboardButton("🇲🇩 Română")],
        [KeyboardButton("🇬🇧 English")],
    ]
    await update.message.reply_text(
        "🌍 Оберіть мову\nAlegeți limba\nChoose language",
        reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True, one_time_keyboard=True)
    )
    return LANG

# ──────────────────────────────────────────────
# Выбор языка
# ──────────────────────────────────────────────
async def set_lang(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    valid = ["🇺🇦 Українська", "🇲🇩 Română", "🇬🇧 English"]

    if not any(v in text for v in valid):
        kb = [[KeyboardButton("🇺🇦 Українська")],
              [KeyboardButton("🇲🇩 Română")],
              [KeyboardButton("🇬🇧 English")]]
        await update.message.reply_text(
            "👆 Оберіть мову кнопкою / Alegeți limba / Please use the buttons",
            reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True, one_time_keyboard=True)
        )
        return LANG

    if "Українська" in text:
        ctx.user_data["lang"] = "uk"
    elif "Română" in text:
        ctx.user_data["lang"] = "ro"
    else:
        ctx.user_data["lang"] = "en"

    name = update.effective_user.first_name or "друг"
    await update.message.reply_text(
        tr(ctx, "welcome").format(name=name),
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove()
    )
    await update.message.reply_text(tr(ctx, "ask_from"), parse_mode="Markdown")
    return ROUTE_FROM

# ──────────────────────────────────────────────
# Шаги оформления заказа (клиент)
# ──────────────────────────────────────────────
async def get_route_from(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ctx.user_data["route_from"] = update.message.text
    await update.message.reply_text(tr(ctx, "ask_to"), parse_mode="Markdown")
    return ROUTE_TO

async def get_route_to(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ctx.user_data["route_to"] = update.message.text
    await update.message.reply_text(tr(ctx, "ask_date"), parse_mode="Markdown")
    return DATE

async def get_date(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ctx.user_data["date"] = update.message.text
    await update.message.reply_text(tr(ctx, "ask_time"), parse_mode="Markdown",
                                    reply_markup=ReplyKeyboardRemove())
    return TIME

async def get_time(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ctx.user_data["time"] = update.message.text
    kb = [tr(ctx, "pass_opts")]
    await update.message.reply_text(
        tr(ctx, "ask_pass"), parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True, one_time_keyboard=True)
    )
    return PASSENGERS

async def get_passengers(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ctx.user_data["passengers"] = update.message.text
    kb = [[tr(ctx, "yes")], [tr(ctx, "no")]]
    await update.message.reply_text(
        tr(ctx, "ask_animals"), parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True, one_time_keyboard=True)
    )
    return ANIMALS

async def get_animals(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ctx.user_data["animals"] = update.message.text
    kb = [
        [KeyboardButton(tr(ctx, "send_loc"), request_location=True)],
        [KeyboardButton(tr(ctx, "write_addr"))],
    ]
    await update.message.reply_text(
        tr(ctx, "ask_pickup"), parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True, one_time_keyboard=True)
    )
    return PICKUP_CHOICE

async def get_pickup_location(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    loc = update.message.location
    ctx.user_data["pickup"] = f"📍 {loc.latitude:.5f}, {loc.longitude:.5f}"
    await update.message.reply_text(
        tr(ctx, "ask_phone"), parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove()
    )
    return PHONE

async def get_pickup_text(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if text == tr(ctx, "write_addr"):
        await update.message.reply_text(
            tr(ctx, "ask_addr"), parse_mode="Markdown",
            reply_markup=ReplyKeyboardRemove()
        )
        return PICKUP_CHOICE
    ctx.user_data["pickup"] = text
    await update.message.reply_text(
        tr(ctx, "ask_phone"), parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove()
    )
    return PHONE

async def get_phone(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ctx.user_data["phone"] = update.message.text
    return await show_review(update, ctx)

# ──────────────────────────────────────────────
# Экран проверки заявки
# ──────────────────────────────────────────────
async def handle_review(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    lang = ctx.user_data.get("lang", "en")
    tl = T[lang]
    user = update.effective_user
    name = user.first_name or "друг"

    if text == tl["btn_send"]:
        d = ctx.user_data
        d["user_id"]  = user.id
        d["username"] = user.username or name
        order_id = db.save_order(d)
        db.upsert_user(user.id, user.username or "", name, lang)

        kb = [[tl["btn_new"]]]
        await update.message.reply_text(
            tl["order_sent"].format(name=name, id=order_id, phone=d["phone"]),
            parse_mode="Markdown",
            reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True)
        )
        # Уведомление суперадмину + всем админам/воркерам
        notify_text = format_admin_notify(d, order_id)
        notify_kb = order_inline_kb(order_id)
        for staff_row in db.get_all_roles():
            uid = staff_row[0]
            try:
                await ctx.bot.send_message(uid, notify_text, parse_mode="Markdown",
                                           reply_markup=notify_kb)
            except Exception:
                pass
        try:
            await ctx.bot.send_message(
                config.SUPER_ADMIN_ID, notify_text,
                parse_mode="Markdown", reply_markup=notify_kb
            )
        except Exception as e:
            logger.error(f"Ошибка отправки суперадмину: {e}")

        ctx.user_data.clear()
        return ConversationHandler.END

    elif text == tl["btn_cancel"]:
        await update.message.reply_text(
            tl["cancelled"],
            reply_markup=ReplyKeyboardMarkup([[tl["btn_new"]]], resize_keyboard=True)
        )
        ctx.user_data.clear()
        return ConversationHandler.END

    elif text == tl["btn_edit"]:
        fields = [
            [tl["edit_from"],   tl["edit_to"]],
            [tl["edit_date"],   tl["edit_time"]],
            [tl["edit_pass"],   tl["edit_animals"]],
            [tl["edit_pickup"], tl["edit_phone"]],
            [tl["back_review"]]
        ]
        await update.message.reply_text(
            tl["edit_choose"], parse_mode="Markdown",
            reply_markup=ReplyKeyboardMarkup(fields, resize_keyboard=True)
        )
        return EDIT_CHOOSE

    return REVIEW

# ──────────────────────────────────────────────
# Редактирование полей
# ──────────────────────────────────────────────
EDIT_KEY_MAP = {
    "edit_from": "route_from", "edit_to": "route_to",
    "edit_date": "date", "edit_time": "time",
    "edit_pass": "passengers", "edit_animals": "animals",
    "edit_pickup": "pickup", "edit_phone": "phone",
}

async def handle_edit_choose(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    lang = ctx.user_data.get("lang", "en")
    tl = T[lang]
    if text == tl["back_review"]:
        return await show_review(update, ctx)
    for key, field in EDIT_KEY_MAP.items():
        if text == tl.get(key):
            ctx.user_data["editing_field"] = field
            await update.message.reply_text(tl["new_value"], parse_mode="Markdown",
                                            reply_markup=ReplyKeyboardRemove())
            return EDIT_VALUE
    return EDIT_CHOOSE

async def handle_edit_value(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    field = ctx.user_data.pop("editing_field", None)
    if field:
        ctx.user_data[field] = update.message.text
    return await show_review(update, ctx)

# ──────────────────────────────────────────────
# Новый заказ
# ──────────────────────────────────────────────
async def new_order(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    return await start(update, ctx)

async def cancel(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    lang = ctx.user_data.get("lang", "en")
    ctx.user_data.clear()
    await update.message.reply_text(T[lang]["cancelled"], reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END

# ══════════════════════════════════════════════
# INLINE CALLBACKS — кнопки для персонала
# ══════════════════════════════════════════════
async def callback_handler(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    data = query.data

    if not R.is_worker(user_id):
        await query.answer("⛔ Нет доступа", show_alert=True)
        return

    # Взять заказ
    if data.startswith("take_"):
        order_id = int(data.split("_")[1])
        order = db.get_order(order_id)
        if not order:
            await query.edit_message_text("❌ Заказ не найден.")
            return
        if order[12] != "новый":
            await query.answer(f"⚠️ Заказ уже имеет статус: {order[12]}", show_alert=True)
            return
        db.update_order_status(order_id, "принят", worker_id=user_id)
        await query.edit_message_text(
            query.message.text + f"\n\n✅ *Взят работником* (ID {user_id})",
            parse_mode="Markdown",
            reply_markup=taken_inline_kb(order_id)
        )
        # Уведомить клиента
        client_id = order[1]
        client_lang = order[3] or "en"
        try:
            await ctx.bot.send_message(
                client_id,
                T[client_lang]["order_taken"].format(id=order_id),
                parse_mode="Markdown"
            )
        except Exception:
            pass

    # Выполнен
    elif data.startswith("done_"):
        order_id = int(data.split("_")[1])
        order = db.get_order(order_id)
        if not order:
            return
        db.update_order_status(order_id, "выполнен")
        await query.edit_message_text(
            query.message.text + "\n\n🏁 *Выполнен!*",
            parse_mode="Markdown"
        )
        client_id = order[1]
        client_lang = order[3] or "en"
        try:
            await ctx.bot.send_message(
                client_id,
                T[client_lang]["order_done"].format(id=order_id),
                parse_mode="Markdown"
            )
        except Exception:
            pass

    # Отклонить
    elif data.startswith("reject_"):
        order_id = int(data.split("_")[1])
        order = db.get_order(order_id)
        if not order:
            return
        db.update_order_status(order_id, "отменён")
        await query.edit_message_text(
            query.message.text + "\n\n❌ *Отклонён*",
            parse_mode="Markdown"
        )
        client_id = order[1]
        client_lang = order[3] or "en"
        try:
            await ctx.bot.send_message(
                client_id,
                T[client_lang]["order_rejected"].format(id=order_id),
                parse_mode="Markdown"
            )
        except Exception:
            pass

# ══════════════════════════════════════════════
# ПАНЕЛЬ ПЕРСОНАЛА — текстовые кнопки
# ══════════════════════════════════════════════
async def staff_menu_handler(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text

    if not R.is_worker(user_id):
        return  # не персонал — игнорируем, диалог обработает

    # ── Новые заказы
    if text == "📋 Новые заказы":
        orders = db.get_new_orders()
        if not orders:
            await update.message.reply_text("📭 Новых заказов нет.",
                                            reply_markup=staff_main_menu(user_id))
            return
        for o in orders:
            kb = order_inline_kb(o[0])
            await update.message.reply_text(format_order_card(o),
                                            parse_mode="Markdown", reply_markup=kb)
        await update.message.reply_text(f"Всего новых: {len(orders)}",
                                        reply_markup=staff_main_menu(user_id))

    # ── Мои заказы
    elif text == "🔧 Мои заказы":
        orders = db.get_orders_by_worker(user_id)
        if not orders:
            await update.message.reply_text("У вас нет активных заказов.",
                                            reply_markup=staff_main_menu(user_id))
            return
        for o in orders:
            kb = taken_inline_kb(o[0])
            await update.message.reply_text(format_order_card(o),
                                            parse_mode="Markdown", reply_markup=kb)
        await update.message.reply_text(f"Ваших заказов: {len(orders)}",
                                        reply_markup=staff_main_menu(user_id))

    # ── Статистика (только админ)
    elif text == "📊 Статистика" and R.is_admin(user_id):
        s = db.get_stats()
        bcast = db.get_broadcasts(limit=5)
        bcast_text = "\n".join(
            [f"  • {b[4]} чел. | {b[3]} | {b[2][:40]}…" for b in bcast]
        ) or "  нет рассылок"
        msg = (
            f"📊 *Статистика Cardon Travel*\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 Пользователей: *{s['users']}*\n"
            f"📦 Заказов всего: *{s['total']}*\n"
            f"  🆕 Новых: {s['new']}\n"
            f"  ✅ Принятых: {s['taken']}\n"
            f"  🏁 Выполненных: {s['done']}\n"
            f"  ❌ Отменённых: {s['cancelled']}\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"📢 Последние рассылки:\n{bcast_text}"
        )
        await update.message.reply_text(msg, parse_mode="Markdown",
                                        reply_markup=staff_main_menu(user_id))

    # ── Рассылка (только админ)
    elif text == "📢 Рассылка" and R.is_admin(user_id):
        ctx.user_data["awaiting_broadcast"] = True
        await update.message.reply_text(
            "📢 *Рассылка всем клиентам*\n\nНапишите текст сообщения.\n"
            "Он будет отправлен всем пользователям бота.\n\n"
            "Отмена: /cancel",
            parse_mode="Markdown",
            reply_markup=ReplyKeyboardRemove()
        )

    # ── Управление ролями (только админ)
    elif text == "👥 Управление ролями" and R.is_admin(user_id):
        await show_roles_menu(update, user_id)

    # ── Очистить заказы (только суперадмин)
    elif text == "🗑 Очистить заказы" and R.is_super_admin(user_id):
        db.clear_orders()
        await update.message.reply_text("🗑 Все заказы удалены. Счётчик сброшен.",
                                        reply_markup=staff_main_menu(user_id))

async def show_roles_menu(update, user_id):
    rows = db.get_all_roles()
    lines = []
    for r in rows:
        uid, role, uname, fname, given_at = r
        name_str = f"@{uname}" if uname else (fname or str(uid))
        lines.append(f"  {role_emoji(role)} {name_str} ({uid}) — {role}")
    roles_text = "\n".join(lines) if lines else "  (нет назначенных ролей)"
    msg = (
        f"👥 *Управление ролями*\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"{roles_text}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"Команды:\n"
        f"/addrole — добавить роль\n"
        f"/removerole — убрать роль"
    )
    await update.message.reply_text(msg, parse_mode="Markdown",
                                    reply_markup=staff_main_menu(user_id))

def role_emoji(role):
    return {"admin": "🛡", "worker": "🔧"}.get(role, "👤")

# ══════════════════════════════════════════════
# ДИАЛОГ РАССЫЛКИ
# ══════════════════════════════════════════════
async def broadcast_text_handler(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not ctx.user_data.get("awaiting_broadcast"):
        return  # не ждём рассылку
    if not R.is_admin(user_id):
        return

    text = update.message.text
    ctx.user_data.pop("awaiting_broadcast", None)

    user_ids = db.get_all_user_ids()
    sent = 0
    failed = 0
    status_msg = await update.message.reply_text(
        f"⏳ Отправка {len(user_ids)} пользователям...",
        reply_markup=staff_main_menu(user_id)
    )

    for uid in user_ids:
        try:
            await ctx.bot.send_message(uid, f"📢 *Cardon Travel:*\n\n{text}",
                                       parse_mode="Markdown")
            sent += 1
            await asyncio.sleep(0.05)  # антиспам задержка
        except Exception:
            failed += 1

    db.save_broadcast(text, user_id, sent)
    await status_msg.edit_text(
        f"✅ Рассылка завершена!\n"
        f"📨 Отправлено: {sent}\n"
        f"❌ Не доставлено: {failed}"
    )

# ══════════════════════════════════════════════
# КОМАНДЫ УПРАВЛЕНИЯ РОЛЯМИ
# ══════════════════════════════════════════════
async def cmd_addrole(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not R.is_admin(user_id):
        return
    await update.message.reply_text(
        "👤 Введите *ID пользователя* которому хотите дать роль:\n"
        "(ID можно узнать через @userinfobot)",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove()
    )
    return ADD_ROLE_ID

async def add_role_get_id(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    try:
        target_id = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Введите числовой ID.")
        return ADD_ROLE_ID
    ctx.user_data["role_target_id"] = target_id
    kb = [["🛡 Админ", "🔧 Работник"]]
    await update.message.reply_text(
        f"Выберите роль для пользователя *{target_id}*:",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(kb, resize_keyboard=True, one_time_keyboard=True)
    )
    return ADD_ROLE_TYPE

async def add_role_get_type(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text
    target_id = ctx.user_data.get("role_target_id")
    if "Админ" in text:
        role = config.ROLE_ADMIN
    elif "Работник" in text:
        role = config.ROLE_WORKER
    else:
        await update.message.reply_text("❌ Выберите роль из кнопок.")
        return ADD_ROLE_TYPE

    db.set_role(target_id, role, user_id)
    await update.message.reply_text(
        f"✅ Пользователю *{target_id}* назначена роль: *{role}*",
        parse_mode="Markdown",
        reply_markup=staff_main_menu(user_id)
    )
    ctx.user_data.pop("role_target_id", None)
    return ConversationHandler.END

async def cmd_removerole(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not R.is_admin(user_id):
        return
    await update.message.reply_text(
        "👤 Введите *ID пользователя* у которого убрать роль:",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove()
    )
    return REMOVE_ROLE_ID

async def remove_role_get_id(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    try:
        target_id = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Введите числовой ID.")
        return REMOVE_ROLE_ID
    if R.is_super_admin(target_id):
        await update.message.reply_text("⛔ Нельзя убрать роль у суперадмина.",
                                        reply_markup=staff_main_menu(user_id))
        return ConversationHandler.END
    db.remove_role(target_id)
    await update.message.reply_text(
        f"✅ Роль пользователя *{target_id}* убрана.",
        parse_mode="Markdown",
        reply_markup=staff_main_menu(user_id)
    )
    return ConversationHandler.END

# ──────────────────────────────────────────────
# /myid — узнать свой ID
# ──────────────────────────────────────────────
async def cmd_myid(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    await update.message.reply_text(
        f"Ваш ID: *{uid}*\nРоль: {R.role_label(uid)}",
        parse_mode="Markdown"
    )

# ──────────────────────────────────────────────
# /cancel — глобальная отмена
# ──────────────────────────────────────────────
async def global_cancel(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    ctx.user_data.clear()
    if R.is_worker(user_id):
        await update.message.reply_text("❌ Отменено.", reply_markup=staff_main_menu(user_id))
    else:
        await update.message.reply_text("❌ Отменено.", reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END

# ══════════════════════════════════════════════
# ЗАПУСК
# ══════════════════════════════════════════════
def main():
    db.init_db()
    app = Application.builder().token(config.BOT_TOKEN).build()

    # ── ConversationHandler — оформление заказа клиентом
    order_conv = ConversationHandler(
        entry_points=[
            CommandHandler("start", start),
            MessageHandler(filters.Regex("^(🚗.*)$"), new_order),
        ],
        states={
            LANG:         [MessageHandler(filters.TEXT & ~filters.COMMAND, set_lang)],
            ROUTE_FROM:   [MessageHandler(filters.TEXT & ~filters.COMMAND, get_route_from)],
            ROUTE_TO:     [MessageHandler(filters.TEXT & ~filters.COMMAND, get_route_to)],
            DATE:         [MessageHandler(filters.TEXT & ~filters.COMMAND, get_date)],
            TIME:         [MessageHandler(filters.TEXT & ~filters.COMMAND, get_time)],
            PASSENGERS:   [MessageHandler(filters.TEXT & ~filters.COMMAND, get_passengers)],
            ANIMALS:      [MessageHandler(filters.TEXT & ~filters.COMMAND, get_animals)],
            PICKUP_CHOICE: [
                MessageHandler(filters.LOCATION, get_pickup_location),
                MessageHandler(filters.TEXT & ~filters.COMMAND, get_pickup_text),
            ],
            PHONE:        [MessageHandler(filters.TEXT & ~filters.COMMAND, get_phone)],
            REVIEW:       [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_review)],
            EDIT_CHOOSE:  [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_edit_choose)],
            EDIT_VALUE:   [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_edit_value)],
        },
        fallbacks=[CommandHandler("cancel", global_cancel)],
        allow_reentry=True,
    )

    # ── ConversationHandler — добавить роль
    addrole_conv = ConversationHandler(
        entry_points=[CommandHandler("addrole", cmd_addrole)],
        states={
            ADD_ROLE_ID:   [MessageHandler(filters.TEXT & ~filters.COMMAND, add_role_get_id)],
            ADD_ROLE_TYPE: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_role_get_type)],
        },
        fallbacks=[CommandHandler("cancel", global_cancel)],
    )

    # ── ConversationHandler — убрать роль
    removerole_conv = ConversationHandler(
        entry_points=[CommandHandler("removerole", cmd_removerole)],
        states={
            REMOVE_ROLE_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, remove_role_get_id)],
        },
        fallbacks=[CommandHandler("cancel", global_cancel)],
    )

    app.add_handler(order_conv)
    app.add_handler(addrole_conv)
    app.add_handler(removerole_conv)

    # ── Inline кнопки (взять/выполнить/отклонить заказ)
    app.add_handler(CallbackQueryHandler(callback_handler))

    # ── Текстовые кнопки панели персонала
    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        staff_menu_handler
    ), group=1)

    # ── Рассылка (текст в режиме ожидания)
    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        broadcast_text_handler
    ), group=2)

    # ── Команды
    app.add_handler(CommandHandler("myid", cmd_myid))
    app.add_handler(CommandHandler("cancel", global_cancel))

    print("✅ Cardon Travel Bot v4 запущен!")
    print(f"   Суперадмин ID: {config.SUPER_ADMIN_ID}")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
