# tgbot.py
import os
import random
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# =============== PDF ===============
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# ---------- Налаштування ----------
TOKEN = '8372574191:AAF0trFbfmmWnPu-c8oqSYHr-gAPq0p5S1A'
PROGRAMS_ROOT = "programs"  # корінь для PDF програм
FONT_NAME = "DejaVuSans"
FONT_PATH = os.path.join(os.path.dirname(__file__), "DejaVuSans.ttf")

bot = telebot.TeleBot(TOKEN)
user_data = {}

# ---------- Реєстрація шрифта (кирилиця) ----------
try:
    if os.path.exists(FONT_PATH):
        pdfmetrics.registerFont(TTFont(FONT_NAME, FONT_PATH))
        HAS_CYR_FONT = True
        print(f"[INFO] Зареєстровано шрифт {FONT_NAME} з {FONT_PATH}")
    else:
        HAS_CYR_FONT = False
        print(f"[WARN] Не знайдено {FONT_PATH}. Буде використано стандартний шрифт (можливі артефакти кирилиці).")
except Exception as e:
    HAS_CYR_FONT = False
    print(f"[WARN] Не вдалося зареєструвати шрифт: {e}")


# =============== ДІЄТА / PDF ===============

def _food_catalog():
    """Ккал + БЖУ на 100 г (реальні значення, спрощені)."""
    return {
        "Вівсянка":          {"kcal": 360, "protein": 12,   "fat": 6,    "carb": 60},
        "Рис (сухий)":       {"kcal": 330, "protein": 7,    "fat": 0.5,  "carb": 75},
        "Гречка (суха)":     {"kcal": 343, "protein": 12.6, "fat": 3.3,  "carb": 68},
        "Макарони (тверд.)": {"kcal": 350, "protein": 10,   "fat": 1.3,  "carb": 72},
        "Картопля":          {"kcal": 77,  "protein": 2,    "fat": 0.4,  "carb": 17},

        "Куряче філе":       {"kcal": 165, "protein": 31,   "fat": 3.6,  "carb": 0},
        "Індичка":           {"kcal": 170, "protein": 29,   "fat": 4,    "carb": 0},
        "Яловичина":         {"kcal": 250, "protein": 26,   "fat": 17,   "carb": 0},
        "Тунець (конс.)":    {"kcal": 130, "protein": 28,   "fat": 1,    "carb": 0},
        "Лосось":            {"kcal": 200, "protein": 20,   "fat": 13,   "carb": 0},
        "Яйця":              {"kcal": 155, "protein": 13,   "fat": 11,   "carb": 1},

        "Сир кисломолочний": {"kcal": 80,  "protein": 16,   "fat": 0.5,  "carb": 2},
        "Йогурт без цукру":  {"kcal": 60,  "protein": 5,    "fat": 2,    "carb": 4},
        "Протеїн (порошок)": {"kcal": 400, "protein": 80,   "fat": 5,    "carb": 8},

        "Овочі мікс":        {"kcal": 40,  "protein": 2,    "fat": 0.2,  "carb": 8},
        "Огірок":            {"kcal": 16,  "protein": 0.8,  "fat": 0.1,  "carb": 3},
        "Помідор":           {"kcal": 18,  "protein": 1,    "fat": 0.2,  "carb": 3.9},
        "Броколі":           {"kcal": 35,  "protein": 3,    "fat": 0.4,  "carb": 7},
        "Салат листовий":    {"kcal": 20,  "protein": 1.5,  "fat": 0.2,  "carb": 3},

        "Яблуко":            {"kcal": 52,  "protein": 0.3,  "fat": 0.2,  "carb": 14},
        "Банан":             {"kcal": 90,  "protein": 1,    "fat": 0.3,  "carb": 21},
        "Горіхи (мікс)":     {"kcal": 600, "protein": 20,   "fat": 50,   "carb": 20},
        "Авокадо":           {"kcal": 160, "protein": 2,    "fat": 15,   "carb": 8},
    }


def _meal_shares():
    """Розподіл калорій по 5 прийомах їжі."""
    return {
        "Сніданок": 0.25,
        "Перекус": 0.10,
        "Обід": 0.30,
        "Полуденок": 0.10,
        "Вечеря": 0.25
    }


# ---------- Денні шаблони (маса/сушка) ----------
def _day_templates_mass():
    """Меню для набору маси — калорійніше."""
    return [
        [("Сніданок", ["Вівсянка", "Яйця", "Банан"]),
         ("Перекус", ["Йогурт без цукру", "Горіхи (мікс)"]),
         ("Обід", ["Рис (сухий)", "Куряче філе", "Овочі мікс"]),
         ("Полуденок", ["Сир кисломолочний", "Яблуко"]),
         ("Вечеря", ["Гречка (суха)", "Тунець (конс.)", "Салат листовий"])],
        [("Сніданок", ["Гречка (суха)", "Яйця", "Яблуко"]),
         ("Перекус", ["Протеїн (порошок)"]),
         ("Обід", ["Макарони (тверд.)", "Куряче філе", "Броколі"]),
         ("Полуденок", ["Йогурт без цукру"]),
         ("Вечеря", ["Картопля", "Індичка", "Овочі мікс"])],
        [("Сніданок", ["Вівсянка", "Сир кисломолочний", "Банан"]),
         ("Перекус", ["Йогурт без цукру", "Горіхи (мікс)"]),
         ("Обід", ["Рис (сухий)", "Яловичина", "Салат листовий"]),
         ("Полуденок", ["Протеїн (порошок)"]),
         ("Вечеря", ["Гречка (суха)", "Лосось", "Овочі мікс"])],
        [("Сніданок", ["Гречка (суха)", "Яйця", "Банан"]),
         ("Перекус", ["Йогурт без цукру"]),
         ("Обід", ["Рис (сухий)", "Куряче філе", "Помідор"]),
         ("Полуденок", ["Сир кисломолочний", "Яблуко"]),
         ("Вечеря", ["Картопля", "Індичка", "Броколі"])],
        [("Сніданок", ["Вівсянка", "Яйця"]),
         ("Перекус", ["Протеїн (порошок)"]),
         ("Обід", ["Макарони (тверд.)", "Куряче філе", "Овочі мікс"]),
         ("Полуденок", ["Йогурт без цукру"]),
         ("Вечеря", ["Гречка (суха)", "Тунець (конс.)", "Салат листовий"])],
        [("Сніданок", ["Гречка (суха)", "Сир кисломолочний", "Банан"]),
         ("Перекус", ["Горіхи (мікс)"]),
         ("Обід", ["Рис (сухий)", "Яловичина", "Овочі мікс"]),
         ("Полуденок", ["Йогурт без цукру"]),
         ("Вечеря", ["Картопля", "Куряче філе", "Помідор"])],
        [("Сніданок", ["Вівсянка", "Йогурт без цукру", "Банан"]),
         ("Перекус", ["Горіхи (мікс)"]),
         ("Обід", ["Макарони (тверд.)", "Куряче філе", "Салат листовий"]),
         ("Полуденок", ["Сир кисломолочний", "Яблуко"]),
         ("Вечеря", ["Гречка (суха)", "Лосось", "Овочі мікс"])],
    ]


def _day_templates_cut():
    """Меню для схуднення — більше білка, менше жирів/крохмалів."""
    return [
        [("Сніданок", ["Вівсянка", "Яйця", "Яблуко"]),
         ("Перекус", ["Сир кисломолочний"]),
         ("Обід", ["Рис (сухий)", "Куряче філе", "Броколі"]),
         ("Полуденок", ["Протеїн (порошок)"]),
         ("Вечеря", ["Гречка (суха)", "Тунець (конс.)", "Салат листовий"])],
        [("Сніданок", ["Гречка (суха)", "Йогурт без цукру"]),
         ("Перекус", ["Яблуко"]),
         ("Обід", ["Картопля", "Індичка", "Овочі мікс"]),
         ("Полуденок", ["Сир кисломолочний"]),
         ("Вечеря", ["Рис (сухий)", "Куряче філе", "Огірок"])],
        [("Сніданок", ["Вівсянка", "Сир кисломолочний"]),
         ("Перекус", ["Протеїн (порошок)"]),
         ("Обід", ["Гречка (суха)", "Куряче філе", "Помідор"]),
         ("Полуденок", ["Йогурт без цукру"]),
         ("Вечеря", ["Картопля", "Тунець (конс.)", "Салат листовий"])],
        [("Сніданок", ["Йогурт без цукру", "Банан"]),
         ("Перекус", ["Сир кисломолочний"]),
         ("Обід", ["Рис (сухий)", "Індичка", "Броколі"]),
         ("Полуденок", ["Протеїн (порошок)"]),
         ("Вечеря", ["Гречка (суха)", "Куряче філе", "Овочі мікс"])],
        [("Сніданок", ["Гречка (суха)", "Яйця"]),
         ("Перекус", ["Йогурт без цукру"]),
         ("Обід", ["Картопля", "Куряче філе", "Овочі мікс"]),
         ("Полуденок", ["Сир кисломолочний"]),
         ("Вечеря", ["Рис (сухий)", "Тунець (конс.)", "Помідор"])],
        [("Сніданок", ["Вівсянка", "Сир кисломолочний"]),
         ("Перекус", ["Яблуко"]),
         ("Обід", ["Гречка (суха)", "Куряче філе", "Огірок"]),
         ("Полуденок", ["Йогурт без цукру"]),
         ("Вечеря", ["Картопля", "Індичка", "Салат листовий"])],
        [("Сніданок", ["Йогурт без цукру", "Банан"]),
         ("Перекус", ["Сир кисломолочний"]),
         ("Обід", ["Рис (сухий)", "Куряче філе", "Броколі"]),
         ("Полуденок", ["Протеїн (порошок)"]),
         ("Вечеря", ["Гречка (суха)", "Тунець (конс.)", "Овочі мікс"])],
    ]


from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

def generate_pdf_diet_7d(chat_id, calories, proteins, fats, carbs, goal_type="mass"):
    """Формує PDF у стилі прикладу: логотип, чистий білий фон, таблиця 1:1 як у макеті."""
    file_path = f"diet_plan_7d_{chat_id}.pdf"
    doc = SimpleDocTemplate(file_path, pagesize=A4, topMargin=40, bottomMargin=40, leftMargin=40, rightMargin=40)
    styles = getSampleStyleSheet()

    if HAS_CYR_FONT:
        for s in styles.byName.values():
            s.fontName = FONT_NAME

    story = []

    # === Логотип (верхній лівий кут) ===
    logo_path = os.path.join(os.path.dirname(__file__), "logo.png")  # встав файл логотипу в папку з ботом
    if os.path.exists(logo_path):
        story.append(Image(logo_path, width=90, height=90))
    else:
        story.append(Paragraph("<b>My Personal Coach</b>", styles["Normal"]))
    story.append(Spacer(1, 6))

    # === Заголовок ===
    story.append(Paragraph("<para align='center'><b>ПЛАН ХАРЧУВАННЯ</b></para>", styles["Title"]))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        f"<b>Ккал:</b> {int(calories)} | <b>Б:</b> {int(proteins)} г | <b>Ж:</b> {int(fats)} г | <b>В:</b> {int(carbs)} г",
        styles["Normal"]
    ))
    story.append(Spacer(1, 12))

    food_db = _food_catalog()
    shares = _meal_shares()
    templates = _day_templates_mass() if goal_type == "mass" else _day_templates_cut()

    for i, day_plan in enumerate(templates, start=1):
        story.append(Spacer(1, 10))
        story.append(Paragraph(f"<b>ДЕНЬ {i}</b>", styles["Heading3"]))
        story.append(Spacer(1, 6))

        data = [["Прийом їжі", "Продукт", "г", "Б", "Ж", "В", "Ккал"]]
        total_p = total_f = total_c = total_kcal = 0

        for meal, prods in day_plan:
            meal_kcal = calories * shares.get(meal, 0.2)
            kcal_per_prod = meal_kcal / max(1, len(prods))
            first = True
            for prod in prods:
                info = food_db.get(prod, {"kcal": 0, "protein": 0, "fat": 0, "carb": 0})
                grams = round((kcal_per_prod * 100) / info["kcal"]) if info["kcal"] > 0 else 0

                # 🔧 Корекція для низькокалорійних продуктів
                if prod in ["Овочі мікс", "Огірок", "Помідор", "Броколі", "Салат листовий"]:
                    grams = min(grams, 250)  # максимум 250 г
                elif prod in ["Яблуко", "Банан", "Авокадо"]:
                    grams = min(grams, 150)  # максимум 150 г

                kcal = round(info["kcal"] * grams / 100)
                p = round(info["protein"] * grams / 100, 1)
                f = round(info["fat"] * grams / 100, 1)
                c = round(info["carb"] * grams / 100, 1)

                data.append([meal if first else "", prod, grams, p, f, c, kcal])
                first = False
                total_p += p
                total_f += f
                total_c += c
                total_kcal += kcal

        data.append(["", "Разом за день:", "", f"{round(total_p)}", f"{round(total_f)}", f"{round(total_c)}", f"{round(total_kcal)}"])

        table = Table(data, colWidths=[75, 150, 45, 45, 45, 45, 55])
        table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), FONT_NAME if HAS_CYR_FONT else "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("ALIGN", (2, 1), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BACKGROUND", (0, 0), (-1, 0), colors.whitesmoke),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
            ("TOPPADDING", (0, 0), (-1, 0), 6),
        ]))
        story.append(table)
        story.append(Spacer(1, 14))

    doc.build(story)
    return file_path




# =============== БОТ ===============

@bot.message_handler(commands=['start'])
def start_page(message):
    welcome_text = (
        "Вітаю! 👋\n\n"
        "Цей бот допоможе тобі отримати програми тренувань та раціони харчування.\n"
        "Спочатку обери тип послуг, який тебе цікавить 💼"
    )
    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton("Розпочати", callback_data="choose_service"),
        InlineKeyboardButton("ℹ️ Про тренера", callback_data="about_me")
    )
    bot.send_message(message.chat.id, welcome_text, reply_markup=markup)



@bot.callback_query_handler(func=lambda call: call.data == "choose_service")
def choose_service(call):
    chat_id = call.message.chat.id
    markup = InlineKeyboardMarkup()
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("Базова програма 📝", callback_data="service_basic"))
    markup.add(InlineKeyboardButton("Базова + раціон 🍽️", callback_data="service_basic_diet"))
    markup.add(InlineKeyboardButton("Повне ведення 💪", callback_data="service_full"))

    bot.send_message(chat_id, "Оберіть тип послуг:", reply_markup=markup)


@bot.callback_query_handler(func=lambda call: call.data in ["service_basic", "service_basic_diet", "service_full"])
def start_user_data(call):
    chat_id = call.message.chat.id
    service_dict = {
        "service_basic": "Базова програма",
        "service_basic_diet": "Базова програма + раціон",
        "service_full": "Повне ведення"
    }
    user_data[chat_id] = {"service": service_dict[call.data]}

    # Якщо користувач обрав "Повне ведення" — одразу надсилаємо посилання і завершуємо
    if call.data == "service_full":
        bot.send_message(
            chat_id,
            "💬 Для повного ведення зверніться безпосередньо до мене:\n👉 [Написати тренеру](https://t.me/serzh_fit)",
            parse_mode="Markdown"
        )
        return  # зупиняємо подальші питання

    # Якщо інший варіант — продовжуємо стандартний процес збору даних
    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton("Чоловік", callback_data="gender_male"),
        InlineKeyboardButton("Жінка", callback_data="gender_female")
    )
    bot.send_message(chat_id, "Оберіть вашу стать:", reply_markup=markup)



@bot.callback_query_handler(func=lambda call: call.data in ["gender_male", "gender_female"])
def ask_age(call):
    chat_id = call.message.chat.id
    gender = "Чоловік" if call.data == "gender_male" else "Жінка"
    user_data.setdefault(chat_id, {})["gender"] = gender
    msg = bot.send_message(chat_id, "Вкажіть ваш вік (у роках):")
    bot.register_next_step_handler(msg, ask_weight)


def ask_weight(message):
    chat_id = message.chat.id
    user_data.setdefault(chat_id, {})["age"] = message.text
    msg = bot.send_message(chat_id, "Вкажіть вашу вагу (кг):")
    bot.register_next_step_handler(msg, ask_height)


def ask_height(message):
    chat_id = message.chat.id
    user_data.setdefault(chat_id, {})["weight"] = message.text
    msg = bot.send_message(chat_id, "Вкажіть ваш зріст (см):")
    bot.register_next_step_handler(msg, ask_activity)


def ask_activity(message):
    chat_id = message.chat.id
    user_data.setdefault(chat_id, {})["height"] = message.text
    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton("Малоактивний", callback_data="activity_low"),
        InlineKeyboardButton("Середня активність", callback_data="activity_medium"),
        InlineKeyboardButton("Висока активність", callback_data="activity_high")
    )
    bot.send_message(chat_id, "Вкажіть вашу активність протягом дня:", reply_markup=markup)


@bot.callback_query_handler(func=lambda call: call.data in ["activity_low", "activity_medium", "activity_high"])
def choose_goal(call):
    chat_id = call.message.chat.id
    activity_dict = {
        "activity_low": "Малоактивний",
        "activity_medium": "Середня активність",
        "activity_high": "Висока активність"
    }
    user_data.setdefault(chat_id, {})["activity"] = activity_dict[call.data]
    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton("Набір маси", callback_data="goal_mass"),
        InlineKeyboardButton("Схуднення", callback_data="goal_cut"),
        InlineKeyboardButton("Рекомпозиція", callback_data="goal_recomp")
    )
    bot.send_message(chat_id, "Оберіть вашу мету:", reply_markup=markup)


@bot.callback_query_handler(func=lambda call: call.data in ["goal_mass", "goal_cut", "goal_recomp"])
def choose_experience(call):
    chat_id = call.message.chat.id
    user_data.setdefault(chat_id, {})["goal"] = call.data
    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton("Новачок 🟢", callback_data="level_beginner"),
        InlineKeyboardButton("Середній 🟡", callback_data="level_intermediate"),
        InlineKeyboardButton("Просунутий 🔴", callback_data="level_advanced")
    )
    bot.send_message(chat_id, "Оберіть ваш рівень підготовки:", reply_markup=markup)


@bot.callback_query_handler(func=lambda call: call.data in ["level_beginner", "level_intermediate", "level_advanced"])
def choose_training_frequency(call):
    chat_id = call.message.chat.id
    level_dict = {
        "level_beginner": "Новачок",
        "level_intermediate": "Середній",
        "level_advanced": "Просунутий"
    }
    user_data.setdefault(chat_id, {})["experience"] = level_dict[call.data]

    # новачок — автоматично 3 дні
    if call.data == "level_beginner":
        user_data[chat_id]["training_frequency"] = 3
        send_final_program(call)
        return

    # середній та просунутий — вибір частоти
    markup = InlineKeyboardMarkup()
    if call.data == "level_intermediate":
        markup.add(
            InlineKeyboardButton("3 рази/тиждень", callback_data="freq_3"),
            InlineKeyboardButton("4 рази/тиждень", callback_data="freq_4")
        )
    elif call.data == "level_advanced":
        markup.add(
            InlineKeyboardButton("3 рази/тиждень", callback_data="freq_3"),
            InlineKeyboardButton("4 рази/тиждень", callback_data="freq_4"),
            InlineKeyboardButton("5 разів/тиждень", callback_data="freq_5")
        )
    bot.send_message(chat_id, "Скільки разів на тиждень ви тренуєтесь?", reply_markup=markup)


# ====== КНОПКА ОПЛАТИ ======
@bot.callback_query_handler(func=lambda call: call.data.startswith("freq_") or call.data == "level_beginner")
def send_final_program(call):
    chat_id = call.message.chat.id

    # якщо обрали кількість тренувань — зберігаємо
    if call.data.startswith("freq_"):
        user_data.setdefault(chat_id, {})["training_frequency"] = int(call.data[-1])

    service = user_data[chat_id]["service"]

    # показуємо кнопку оплати
    markup = InlineKeyboardMarkup()
    if service == "Базова програма":
        markup.add(InlineKeyboardButton("💳 Оплатити 300 грн", callback_data="pay_basic"))
        price_text = "300 грн"
    elif service == "Базова програма + раціон":
        markup.add(InlineKeyboardButton("💳 Оплатити 450 грн", callback_data="pay_diet"))
        price_text = "450 грн"
    else:
        bot.send_message(chat_id, "Для цього типу послуги оплата не потрібна.")
        return

    bot.send_message(
        chat_id,
        f"✅ Усі дані отримано!\n\n"
        f"Для завершення оформлення натисніть кнопку нижче для оплати ({price_text}) 👇",
        reply_markup=markup
    )


# ====== ОБРОБКА ОПЛАТИ ======
@bot.callback_query_handler(func=lambda call: call.data in ["pay_basic", "pay_diet"])
def handle_payment(call):
    chat_id = call.message.chat.id
    service = "Базова програма" if call.data == "pay_basic" else "Базова програма + раціон"

    bot.answer_callback_query(call.id, "Оплату підтверджено ✅")
    bot.send_message(chat_id, f"✅ Оплату за {service} отримано!")

    # Після оплати викликаємо функцію з формування програми
    try:
        send_final_program_after_payment(call)
    except Exception as e:
        print(f"[ERROR] handle_payment: {e}")
        bot.send_message(chat_id, "⚠️ Виникла помилка при формуванні програми після оплати.")


# ====== ФОРМУВАННЯ ПРОГРАМИ ПІСЛЯ ОПЛАТИ ======
def send_final_program_after_payment(call):
    """Це копія твого старого send_final_program, яка виконується тільки після оплати."""
    chat_id = call.message.chat.id

    goal = user_data[chat_id]["goal"]
    gender = user_data[chat_id]["gender"]
    level = user_data[chat_id]["experience"]
    freq = user_data[chat_id]["training_frequency"]
    service = user_data[chat_id]["service"]

    bot.send_message(chat_id, f"✅ Формую вашу індивідуальну програму ({service})...")

    # ========== Надсилання програми тренувань з папок ==========
    level_folder = "beginner" if level == "Новачок" else "intermediate" if level == "Середній" else "advanced"
    gender_code = "male" if gender == "Чоловік" else "female"
    goal_code = "cut" if goal == "goal_cut" else "mass"

    if level == "Новачок":
        possible_files = (
            [f"{gender_code}_{goal_code}_1.pdf", f"{gender_code}_{goal_code}_2.pdf"]
            if (gender_code == "male" and goal_code == "mass")
            else [f"{gender_code}_{goal_code}.pdf"]
        )
    else:
        possible_files = [f"{gender_code}_{goal_code}_{freq}.pdf", f"{gender_code}_{goal_code}_{freq}.1.pdf"]

    for name in possible_files:
        pdf_path = os.path.join(PROGRAMS_ROOT, level_folder, name)
        if os.path.exists(pdf_path):
            with open(pdf_path, "rb") as pdf_file:
                bot.send_document(chat_id, pdf_file, caption=f"📄 Ваша програма тренувань ({service}) готова!")
            bot.send_message(
                chat_id,
                "🎥 Відео до програми:\nПереглянь техніку виконання вправ тут:\n👉 [Перейти до відео-бібліотеки](https://t.me/s9fitvideo)",
                parse_mode="Markdown"
            )
            break

    # ========== КБЖУ і PDF раціон ==========
    if service in ["Базова програма", "Базова програма + раціон"]:
        try:
            weight = float(user_data[chat_id]["weight"])
            height = float(user_data[chat_id]["height"])
            age = int(user_data[chat_id]["age"])
            activity = user_data[chat_id]["activity"]

            if gender == "Чоловік":
                bmr = 66.47 + (13.75 * weight) + (5.0 * height) - (6.75 * age)
            else:
                bmr = 655.1 + (9.563 * weight) + (1.85 * height) - (4.676 * age)

            activity_factor = {"Малоактивний": 1.2, "Середня активність": 1.5, "Висока активність": 1.8}
            tdee = bmr * activity_factor.get(activity, 1.5)

            if goal == "goal_cut":
                calories = tdee * 0.8
                p_ratio, f_ratio, c_ratio = 0.35, 0.25, 0.40
            elif goal == "goal_mass":
                calories = tdee * 1.1
                p_ratio, f_ratio, c_ratio = 0.25, 0.25, 0.50
            else:
                calories = tdee
                p_ratio, f_ratio, c_ratio = 0.30, 0.25, 0.45

            proteins = (calories * p_ratio) / 4
            fats = (calories * f_ratio) / 9
            carbs = (calories * c_ratio) / 4

            if activity == "Малоактивний":
                carbs *= 0.9
            elif activity == "Висока активність":
                carbs *= 1.1

            kbju = (
                f"🍽️ Орієнтовний КБЖУ:\n"
                f"Калорії: {int(calories)} ккал\n"
                f"Білки: {int(proteins)} г\n"
                f"Жири: {int(fats)} г\n"
                f"Вуглеводи: {int(carbs)} г"
            )
            bot.send_message(chat_id, kbju)

            if service == "Базова програма + раціон":
                pdf_week = generate_pdf_diet_7d(
                    chat_id,
                    calories,
                    proteins,
                    fats,
                    carbs,
                    goal_type="mass" if goal == "goal_mass" else "cut"
                )
                if os.path.exists(pdf_week):
                    with open(pdf_week, "rb") as f:
                        bot.send_document(chat_id, f, caption="📋 Ваш раціон на 7 днів готовий!")
                    os.remove(pdf_week)
        except Exception as e:
            print("[WARN] Не вдалося порахувати КБЖУ:", e)
@bot.callback_query_handler(func=lambda call: call.data == "about_me")
def about_me(call):
    text = (
        "👋 Привіт! Мене звати **Сергій Остапчук**, я сертифікований тренер і засновник *My Personal Coach*.\n\n"
        "🏋️‍♂️ Понад 6 років у фітнес-індустрії.\n"
        "Спеціалізуюсь на:\n"
        "• індивідуальних програмах тренувань\n"
        "• складанні раціонів і підборі КБЖУ\n"
        "• роботі з тілом: набір маси, сушка, рекомпозиція\n\n"
        "📍 Місце роботи: Одеса\n"
        "📲 Telegram для співпраці: [@serzh_fit](https://t.me/serzh_fit)\n"
        "📸 Instagram: [@serzh.fit](https://www.instagram.com/serzh.fit)"
    )

    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("⬅️ Повернутись до головного меню", callback_data="back_to_menu"))
    bot.send_message(call.message.chat.id, text, parse_mode="Markdown", reply_markup=markup)


@bot.callback_query_handler(func=lambda call: call.data == "back_to_menu")
def back_to_menu(call):
    welcome_text = (
        "👋 Повертаємось до головного меню!\n\n"
        "Оберіть, що вас цікавить 👇"
    )
    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton("Розпочати", callback_data="choose_service"),
        InlineKeyboardButton("ℹ️ Про тренера", callback_data="about_me")
    )
    bot.send_message(call.message.chat.id, welcome_text, reply_markup=markup)

# Запуск бота
if __name__ == "__main__":
    print("[INFO] Бот стартує. Очікуємо оновлення...")
    bot.polling(none_stop=True)
