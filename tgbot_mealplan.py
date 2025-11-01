# tgbot.py — оновлена фінальна версія

import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import random
import os

# ===== PDF =====
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# =========================
# ГЕНЕРАЦІЯ PDF РАЦІОНУ 7 ДНІВ
# =========================

def _food_catalog():
    return {
        "Вівсянка": 360, "Рис (сухий)": 330, "Гречка (суха)": 343, "Макарони (тверд.)": 350, "Картопля": 77,
        "Куряче філе": 165, "Яловичина": 250, "Тунець (конс.)": 130, "Яйця (шт.)": 155, "Сир кисломолочний": 80,
        "Протеїн (порошок)": 400, "Індичка": 170, "Лосось": 200,
        "Банан": 90, "Яблуко": 52, "Овочі мікс": 40, "Йогурт без цукру": 60, "Мигдаль": 600, "Авокадо": 160
    }


def _day_templates():
    return [
        [
            ("Сніданок", ["Вівсянка", "Яйця (шт.)", "Банан"]),
            ("Перекус", ["Йогурт без цукру", "Мигдаль"]),
            ("Обід", ["Рис (сухий)", "Куряче філе", "Овочі мікс"]),
            ("Полуденок", ["Протеїн (порошок)", "Яблуко"]),
            ("Вечеря", ["Гречка (суха)", "Тунець (конс.)", "Овочі мікс"]),
        ],
        [
            ("Сніданок", ["Гречка (суха)", "Яйця (шт.)"]),
            ("Перекус", ["Сир кисломолочний", "Банан"]),
            ("Обід", ["Картопля", "Яловичина", "Овочі мікс"]),
            ("Полуденок", ["Йогурт без цукру", "Мигдаль"]),
            ("Вечеря", ["Рис (сухий)", "Куряче філе", "Овочі мікс"]),
        ],
        [
            ("Сніданок", ["Вівсянка", "Яйця (шт.)", "Яблуко"]),
            ("Перекус", ["Протеїн (порошок)"]),
            ("Обід", ["Макарони (тверд.)", "Індичка", "Овочі мікс"]),
            ("Полуденок", ["Сир кисломолочний"]),
            ("Вечеря", ["Гречка (суха)", "Лосось", "Овочі мікс"]),
        ],
        # ... (до 10 днів можна додати)
    ]


def _meal_shares():
    return {
        "Сніданок": 0.25,
        "Перекус": 0.10,
        "Обід": 0.30,
        "Полуденок": 0.10,
        "Вечеря": 0.25
    }


def _calc_grams_for_product(kcal_target, kcal_per_100g):
    if kcal_per_100g <= 0:
        return 0
    grams = round((kcal_target * 100.0) / kcal_per_100g)
    return max(0, grams)


def generate_pdf_diet_7d(chat_id, calories, proteins, fats, carbs):
    file_path = f"diet_plan_7d_{chat_id}.pdf"
    pdfmetrics.registerFont(TTFont('DejaVuSans', 'DejaVuSans.ttf'))

    doc = SimpleDocTemplate(file_path, pagesize=A4)
    styles = getSampleStyleSheet()
    styles["Normal"].fontName = "DejaVuSans"
    styles["Title"].fontName = "DejaVuSans"

    content = [
        Paragraph("🍽️ Індивідуальний план харчування — 7 днів", styles["Title"]),
        Spacer(1, 10),
        Paragraph(
            f"<b>Калорії:</b> {int(calories)} ккал | <b>Б:</b> {int(proteins)} г | <b>Ж:</b> {int(fats)} г | <b>В:</b> {int(carbs)} г",
            styles["Normal"]
        ),
        Spacer(1, 12)
    ]

    food_kcal = _food_catalog()
    templates = _day_templates()
    shares = _meal_shares()

    for day_idx, day_plan in enumerate(templates, start=1):
        content.append(Paragraph(f"День {day_idx}", styles["Heading3"]))
        table_data = [["Прийом їжі", "Продукт", "Грамів", "Ккал"]]

        for meal_name, products in day_plan:
            meal_kcal = calories * shares.get(meal_name, 0.2)
            per_product_kcal = meal_kcal / len(products)
            first_row = True
            for prod in products:
                kcal100 = food_kcal.get(prod, 0)
                grams = _calc_grams_for_product(per_product_kcal, kcal100)
                kc = round(grams * kcal100 / 100.0)
                table_data.append([
                    meal_name if first_row else "",
                    prod, str(grams), str(kc)
                ])
                first_row = False

        table = Table(table_data, colWidths=[80, 180, 70, 60])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ALIGN', (2, 1), (3, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTNAME', (0, 0), (-1, -1), 'DejaVuSans')
        ]))
        content.append(table)
        content.append(Spacer(1, 10))

    doc.build(content)
    return file_path
