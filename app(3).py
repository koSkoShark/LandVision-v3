import base64
import hashlib
import html as html_lib
import inspect
import json
import time
import urllib.parse
import urllib.request
import os
import re

import pandas as pd
import plotly.express as px
import streamlit as st
import streamlit.components.v1 as components
from google import genai
from google.genai import types

import io
import math
from pathlib import Path
from urllib.parse import quote

import numpy as np
import pydeck as pdk
import requests
import folium
from folium.plugins import Draw
from streamlit_folium import st_folium

# --- Иконка (файл icon.png лежит рядом с app.py) ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ICON_PATH = os.path.join(BASE_DIR, "icon.png")


def _load_icon():
    try:
        from PIL import Image
        if os.path.exists(ICON_PATH):
            return Image.open(ICON_PATH)
    except Exception:
        pass
    return "🏗️"


# --- Настройка страницы ---
st.set_page_config(
    page_title="LANDVISION — AI Land & Construction Analysis",
    page_icon=_load_icon(),
    layout="wide"
)

# --- Логотип (SVG, встроен в код) ---
LOGO_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#0F766E"/><stop offset="1" stop-color="#0E4F8B"/>'
    '</linearGradient></defs>'
    '<rect width="64" height="64" rx="14" fill="url(#g)"/>'
    '<rect x="14" y="30" width="10" height="20" rx="1.5" fill="#fff"/>'
    '<rect x="27" y="20" width="10" height="30" rx="1.5" fill="#fff"/>'
    '<rect x="40" y="26" width="10" height="24" rx="1.5" fill="#fff" opacity=".85"/>'
    '<circle cx="47" cy="15" r="5" fill="#F59E0B"/></svg>'
)
LOGO_B64 = base64.b64encode(LOGO_SVG.encode("utf-8")).decode("ascii")
LOGO_IMG = f'<img src="data:image/svg+xml;base64,{LOGO_B64}" width="44" height="44" alt="LANDVISION">'

# --- Стилизация: цвета, шрифт, кнопки ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --lv-primary: #0F766E;
    --lv-primary-2: #14B8A6;
    --lv-navy: #0E4F8B;
    --lv-accent: #F59E0B;
    --lv-bg: #F4F7FA;
    --lv-card: #FFFFFF;
    --lv-text: #0F172A;
    --lv-muted: #64748B;
}

/* Шрифт (иконки Streamlit не трогаем) */
.stApp, .stApp p, .stApp label, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp input, .stApp textarea, .stApp button, .stApp [data-testid="stMarkdownContainer"] {
    font-family: 'Inter', 'Segoe UI', Roboto, Arial, sans-serif;
}
.stApp { background: var(--lv-bg); }
h1, h2, h3 { color: var(--lv-text); letter-spacing: -0.01em; }

/* Шапка */
.hero {
    background: linear-gradient(135deg, #0F766E 0%, #0E4F8B 100%);
    border-radius: 20px; padding: 26px 30px; margin-bottom: 18px;
    box-shadow: 0 10px 30px rgba(14, 79, 139, 0.18);
}
.hero-title {
    display: flex; align-items: center; gap: 14px;
    color: #FFFFFF; font-size: 2.3rem; font-weight: 800; letter-spacing: 0.02em;
}
.hero-sub { color: rgba(255,255,255,0.88); font-size: 1.05rem; margin-top: 6px; }

/* Карточки */
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 16px;
}
div[data-testid="stVerticalBlockBorderWrapper"] > div[data-testid="stVerticalBlock"] {
    gap: 0.9rem;
}
[data-testid="stMetric"] {
    background: var(--lv-card); border: 1px solid #E2E8F0; border-radius: 14px;
    padding: 14px 16px; box-shadow: 0 2px 10px rgba(15, 23, 42, 0.05);
}
[data-testid="stMetricLabel"] { color: var(--lv-muted); }

/* Кнопки */
.stButton > button, .stDownloadButton > button {
    border-radius: 12px; font-weight: 600; padding: 0.6rem 1.1rem;
    border: 1px solid rgba(15, 118, 110, 0.35); transition: all 0.15s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    transform: translateY(-1px); box-shadow: 0 6px 16px rgba(15, 118, 110, 0.18);
    border-color: var(--lv-primary);
}
.stButton > button[kind="primary"], button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(135deg, #0F766E, #14B8A6); color: #FFFFFF; border: none;
    box-shadow: 0 6px 18px rgba(15, 118, 110, 0.30);
}
.stButton > button[kind="primary"]:hover, button[data-testid="stBaseButton-primary"]:hover {
    filter: brightness(1.05);
}

/* Поля ввода */
.stTextInput input, .stNumberInput input, .stTextArea textarea {
    border-radius: 10px;
}

/* Вкладки */
.stTabs [data-baseweb="tab"] { font-weight: 600; padding: 10px 18px; }
.stTabs [aria-selected="true"] { color: var(--lv-primary); }

/* Боковая панель */
section[data-testid="stSidebar"] { border-right: 1px solid #D6E6E3; }
.side-brand { display: flex; align-items: center; gap: 10px; margin-bottom: 6px; }
.side-brand span { font-size: 1.35rem; font-weight: 800; color: var(--lv-primary); }

/* Сообщения чата */
[data-testid="stChatMessage"] {
    background: var(--lv-card); border: 1px solid #E2E8F0; border-radius: 14px;
}
</style>
""", unsafe_allow_html=True)


# --- Совместимость с разными версиями Streamlit ---
def stretch(fn):
    """width='stretch' (новые версии) или use_container_width=True (старые)."""
    try:
        params = inspect.signature(fn).parameters
    except (TypeError, ValueError):
        return {}
    if "width" in params:
        return {"width": "stretch"}
    if "use_container_width" in params:
        return {"use_container_width": True}
    return {}


def get_secret(name, default=""):
    try:
        return st.secrets.get(name, default)
    except Exception:
        return default


# --- Словарь переводов (RU / KZ / EN) ---
TR = {
    "Русский": {
        "team_info": "Команда: **UMBRELLA** | Группа: **АЖИОЗ 25-14**",
        "lang_label": "🌐 Язык интерфейса / Тіл / Language",
        "api_label": "🔑 Google Gemini API Key",
        "api_help": "Получить бесплатно в Google AI Studio",
        "kb_title": "**База знаний прототипа:**",
        "kb_items": "- СНиП РК 3.01-01-2008 (Градостроительство)\n- ПДП г. Алматы (зонирование)\n- Геоаналитика спроса 2GIS/OpenData",
        "subtitle": "Интеллектуальная система оценки градостроительного и коммерческого потенциала земельного участка",
        "sec1_title": "1. Параметры земельного участка",
        "district_label": "Район / Локация (г. Алматы)",
        "districts": [
            "Бостандыкский р-н (мкр. Орбита-3)",
            "Алмалинский р-н (ул. Толе би / Байтурсынова)",
            "Медеуский р-н (пр. Достык)",
            "Ауэзовский р-н (мкр. Аксай-4)",
            "Наурызбайский р-н (мкр. Калкаман)"
        ],
        "cadastral_label": "Кадастровый номер (опционально)",
        "area_label": "Площадь участка (соток)",
        "area_caption": "Общая площадь",
        "zoning_label": "Целевое назначение (ПДП)",
        "zonings": ["Коммерческая застройка (ОД)", "Многофункциональный комплекс", "ИЖС / МЖК (Ж-2)"],
        "budget_label": "Ориентировочный бюджет (млн ₸)",
        "neighbors_label": "Окружение в радиусе 500 м",
        "neighbors_opts": ["Жилой массив (высокая плотность)", "Школа / ВУЗ", "Остановка общественного транспорта", "Бизнес-центр", "Крупный ТРЦ"],
        "neighbors_def": ["Жилой массив (высокая плотность)", "Остановка общественного транспорта"],
        "btn_run": "🚀 Запустить ИИ-анализ участка",
        "spinner": "ИИ анализирует ПДП, ограничения СНиП РК, конкурентов и считает смету...",
        "success": "Анализ участка успешно завершён!",
        "m1": "Макс. пятно застройки",
        "m2": "Спрос: Минимаркет",
        "m2_delta": "+Высокий",
        "m3": "Спрос: Аптека",
        "m3_delta": "+Стабильный",
        "m4": "Спрос: Офисы",
        "m4_delta": "Средний",
        "chart_title": "Сравнение инвестиций и выручки по вариантам (млн ₸)",
        "chart_x": "Вариант застройки",
        "chart_bars": ["А: Стрит-ритейл (1 эт.)", "Б: Коммерц. центр (2 эт.)", "В: МФК (3 эт.)"],
        "chart_cost": "Стоимость строительства (млн ₸)",
        "chart_rev": "Ожидаемый доход за 5 лет (млн ₸)",
        "expander": "🔍 Показать системный промпт ИИ (для отчёта КТ 3)",
        "api_warn": "Включён резервный аналитический модуль (API-ключ не задан или недоступен)."
    },
    "Қазақша": {
        "team_info": "Команда: **UMBRELLA** | Топ: **АЖИОЗ 25-14**",
        "lang_label": "🌐 Тілді таңдау / Язык / Language",
        "api_label": "🔑 Google Gemini API кілті",
        "api_help": "Google AI Studio-дан тегін алуға болады",
        "kb_title": "**Прототиптің білім базасы:**",
        "kb_items": "- ҚР ҚНжЕ 3.01-01-2008 (Қала құрылысы)\n- Алматы қ. БЖЖ (аймақтарға бөлу)\n- 2GIS/OpenData сұраныс геоаналитикасы",
        "subtitle": "Жер учаскесінің қала құрылысы және коммерциялық әлеуетін бағалаудың зияткерлік жүйесі",
        "sec1_title": "1. Жер учаскесінің параметрлері",
        "district_label": "Аудан / Орналасқан жері (Алматы қ.)",
        "districts": [
            "Бостандық ауданы (Орбита-3 ықш.)",
            "Алмалы ауданы (Төле би / Байтұрсынов көш.)",
            "Медеу ауданы (Достық даңғ.)",
            "Әуезов ауданы (Ақсай-4 ықш.)",
            "Наурызбай ауданы (Қалқаман ықш.)"
        ],
        "cadastral_label": "Кадастрлық нөмір (міндетті емес)",
        "area_label": "Учаске ауданы (сотық)",
        "area_caption": "Жалпы ауданы",
        "zoning_label": "Нысаналы мақсаты (БЖЖ)",
        "zonings": ["Коммерциялық құрылыс (ҚІ)", "Көпфункционалды кешен", "ЖТҚ / КТҮ (Ж-2)"],
        "budget_label": "Болжамды бюджет (млн ₸)",
        "neighbors_label": "500 м радиустағы қоршаған орта",
        "neighbors_opts": ["Тұрғын үй массиві (тығыздығы жоғары)", "Мектеп / ЖОО", "Қоғамдық көлік аялдамасы", "Бизнес-орталық", "Ірі СОО"],
        "neighbors_def": ["Тұрғын үй массиві (тығыздығы жоғары)", "Қоғамдық көлік аялдамасы"],
        "btn_run": "🚀 Учаскеге ЖИ-талдау жүргізу",
        "spinner": "ЖИ БЖЖ, ҚР ҚНжЕ шектеулерін, бәсекелестерді талдап, сметаны есептеуде...",
        "success": "Учаскені талдау сәтті аяқталды!",
        "m1": "Макс. құрылыс ізі",
        "m2": "Сұраныс: Шағын маркет",
        "m2_delta": "+Жоғары",
        "m3": "Сұраныс: Дәріхана",
        "m3_delta": "+Тұрақты",
        "m4": "Сұраныс: Кеңселер",
        "m4_delta": "Орташа",
        "chart_title": "Нұсқалар бойынша инвестиция мен табысты салыстыру (млн ₸)",
        "chart_x": "Құрылыс нұсқасы",
        "chart_bars": ["А: Стрит-ритейл (1 қабат)", "Б: Коммерц. орталық (2 қабат)", "В: КФК (3 қабат)"],
        "chart_cost": "Құрылыс құны (млн ₸)",
        "chart_rev": "5 жылдағы күтілетін табыс (млн ₸)",
        "expander": "🔍 ЖИ жүйелік промптын көрсету (3-БН есебі үшін)",
        "api_warn": "Резервтік аналитикалық модуль қосылды (API-кілт енгізілмеген)."
    },
    "English": {
        "team_info": "Team: **UMBRELLA** | Group: **AZhIOZ 25-14**",
        "lang_label": "🌐 Language / Язык / Тіл",
        "api_label": "🔑 Google Gemini API Key",
        "api_help": "Get a free key in Google AI Studio",
        "kb_title": "**Prototype Knowledge Base:**",
        "kb_items": "- SNiP RK 3.01-01-2008 (Urban Planning)\n- Almaty Master Plan (Zoning)\n- 2GIS / OpenData Demand Analytics",
        "subtitle": "AI-Powered Urban Planning & Commercial Potential Assessment System for Land Plots",
        "sec1_title": "1. Land Plot Parameters",
        "district_label": "District / Location (Almaty)",
        "districts": [
            "Bostandyk District (Orbita-3 microdistrict)",
            "Almaly District (Tole Bi / Baitursynov st.)",
            "Medeu District (Dostyk ave.)",
            "Auezov District (Aksay-4 microdistrict)",
            "Nauryzbay District (Kalkaman microdistrict)"
        ],
        "cadastral_label": "Cadastral Number (optional)",
        "area_label": "Plot Area (sotka / 100 m²)",
        "area_caption": "Total area",
        "zoning_label": "Designated Land Use (Zoning)",
        "zonings": ["Commercial Development (OD)", "Mixed-Use Complex", "Residential Development (Zh-2)"],
        "budget_label": "Estimated Budget (mln ₸)",
        "neighbors_label": "Surroundings within 500 m radius",
        "neighbors_opts": ["High-density residential area", "School / University", "Public transport stop", "Business center", "Large shopping mall"],
        "neighbors_def": ["High-density residential area", "Public transport stop"],
        "btn_run": "🚀 Run AI Plot Analysis",
        "spinner": "AI is analyzing zoning regulations, SNiP RK limits, competitors, and CAPEX...",
        "success": "Land plot analysis completed successfully!",
        "m1": "Max Building Footprint",
        "m2": "Demand: Minimarket",
        "m2_delta": "+High",
        "m3": "Demand: Pharmacy",
        "m3_delta": "+Steady",
        "m4": "Demand: Offices",
        "m4_delta": "Moderate",
        "chart_title": "CAPEX vs. 5-Year Projected Revenue by Option (mln ₸)",
        "chart_x": "Development Option",
        "chart_bars": ["A: Street Retail (1 fl.)", "B: Commercial Center (2 fl.)", "C: Mixed-Use (3 fl.)"],
        "chart_cost": "Construction Cost (mln ₸)",
        "chart_rev": "Projected 5-Year Revenue (mln ₸)",
        "expander": "🔍 Show AI System Prompt (for KT 3 Report)",
        "api_warn": "Fallback analytical engine active (API key not provided or unavailable)."
    }
}


# --- Новые строки интерфейса (RU / KZ / EN) ---
TR_NEW = {
    "Русский": {
        "tab_analysis": "📊 Анализ участка",
        "tab_assistant": "🤖 ИИ-ассистент",
        "loc_mode_label": "Как указать локацию",
        "loc_mode_list": "Выбрать район",
        "loc_mode_custom": "Свой адрес / координаты",
        "custom_address_label": "Адрес или название места",
        "custom_address_ph": "Например: мкр. Самал-2, д. 15",
        "lat_label": "Широта",
        "lon_label": "Долгота",
        "custom_loc_default": "Выбранная точка ({lat:.4f}, {lon:.4f})",
        "cadastral_ph": "Например: 20-313-029-142",
        "cad_ok": "Формат кадастрового номера корректен: {num}",
        "cad_bad": "Неверный формат. Ожидается вид 20-313-029-142 (4 группы цифр через дефис).",
        "cad_note": "Проверяется только формат. Сверка с реестром (egov.kz) в прототипе не выполняется.",
        "other_opt": "Другое (ввести вручную)",
        "zoning_other_label": "Укажите назначение вручную",
        "neighbors_extra_label": "Другое окружение (необязательно)",
        "notes_label": "Пожелания к анализу (необязательно)",
        "notes_ph": "Например: нужен паркинг на 20 мест, без общепита",
        "crime_label": "Уровень преступности в районе",
        "crime_auto": "Авто (по району)",
        "crime_levels": ["Низкий", "Средний", "Повышенный"],
        "crime_unknown": "Нет данных",
        "crime_metric": "Уровень преступности",
        "crime_demo_note": "⚠️ Демо-оценка для прототипа, не официальная статистика. Для реальных данных подключите официальную статистику (qamqor.gov.kz).",
        "crime_live_note": "Источник: КПСиСУ (gis.kgp.kz). За {year} г. в радиусе {radius} м зарегистрировано правонарушений: {count}. Уровень рассчитан относительно среднего по 5 опорным точкам Алматы.",
        "crime_live_fail": "Данные КПСиСУ сейчас недоступны, показана демо-оценка.",
        "map_caption": "Точка на карте: {lat:.4f}, {lon:.4f}",
        "result_hint": "Заполните параметры и нажмите «Запустить ИИ-анализ участка».",
        "assistant_title": "ИИ-ассистент LANDVISION",
        "assistant_intro": "Задайте вопрос по участку, нормам или вариантам застройки — текстом или голосом. Ассистент учитывает параметры участка и последний анализ.",
        "assistant_no_key": "Введите Google Gemini API Key в боковой панели, чтобы включить ассистента.",
        "assistant_ph": "Спросите про участок, СНиП, окупаемость...",
        "assistant_thinking": "Ассистент думает...",
        "assistant_clear": "🗑️ Очистить чат",
        "err_key": "Не удалось авторизоваться: проверьте API-ключ Google Gemini.",
        "err_quota": "Превышен лимит запросов API. Подождите минуту и повторите.",
        "err_net": "Нет связи с сервисом ИИ. Проверьте интернет и повторите.",
        "err_generic": "Ассистент временно недоступен. Попробуйте ещё раз.",
        "err_empty": "ИИ вернул пустой ответ. Переформулируйте вопрос.",
        "voice_title": "🎤 Голосовой ввод",
        "voice_hint": "Нажмите на микрофон, продиктуйте вопрос и остановите запись.",
        "voice_unsupported": "Голосовой ввод недоступен в этой версии Streamlit (нужна 1.39+). Обновите streamlit в requirements.txt.",
        "voice_transcribing": "Распознаю речь...",
        "voice_fail": "Не удалось распознать речь. Попробуйте ещё раз.",
        "voice_speak": "🔊 Озвучить ответ",
        "voice_stop": "⏹ Стоп",
        "voice_tts_note": "Озвучка работает средствами браузера. Голос для казахского языка может отсутствовать на устройстве.",
        "key_secret": "🔐 API-ключ подключён через Secrets",
    },
    "Қазақша": {
        "tab_analysis": "📊 Учаскені талдау",
        "tab_assistant": "🤖 ЖИ-ассистент",
        "loc_mode_label": "Орналасқан жерді көрсету тәсілі",
        "loc_mode_list": "Аудан таңдау",
        "loc_mode_custom": "Өз мекенжайым / координатам",
        "custom_address_label": "Мекенжай немесе орын атауы",
        "custom_address_ph": "Мысалы: Самал-2 ықш., 15 үй",
        "lat_label": "Ендік",
        "lon_label": "Бойлық",
        "custom_loc_default": "Таңдалған нүкте ({lat:.4f}, {lon:.4f})",
        "cadastral_ph": "Мысалы: 20-313-029-142",
        "cad_ok": "Кадастрлық нөмір форматы дұрыс: {num}",
        "cad_bad": "Формат қате. Күтілетін түрі: 20-313-029-142 (сызықшамен бөлінген 4 топ сан).",
        "cad_note": "Тек формат тексеріледі. Прототипте тізіліммен (egov.kz) салыстыру жасалмайды.",
        "other_opt": "Басқа (қолмен енгізу)",
        "zoning_other_label": "Мақсатты қолмен көрсетіңіз",
        "neighbors_extra_label": "Басқа қоршаған орта (міндетті емес)",
        "notes_label": "Талдауға қатысты тілектер (міндетті емес)",
        "notes_ph": "Мысалы: 20 орындық паркинг керек, қоғамдық тамақтану болмасын",
        "crime_label": "Аудандағы қылмыс деңгейі",
        "crime_auto": "Авто (аудан бойынша)",
        "crime_levels": ["Төмен", "Орташа", "Жоғары"],
        "crime_unknown": "Дерек жоқ",
        "crime_metric": "Қылмыс деңгейі",
        "crime_demo_note": "⚠️ Прототипке арналған демо-бағалау, ресми статистика емес. Нақты дерек үшін ресми статистиканы (qamqor.gov.kz) қосыңыз.",
        "crime_live_note": "Дереккөзі: КПСиСУ (gis.kgp.kz). {year} жылы {radius} м радиуста тіркелген құқық бұзушылық: {count}. Деңгей Алматыдағы 5 тірек нүктенің орташа мәніне қатысты есептелген.",
        "crime_live_fail": "КПСиСУ деректері қазір қолжетімсіз, демо-бағалау көрсетілді.",
        "map_caption": "Картадағы нүкте: {lat:.4f}, {lon:.4f}",
        "result_hint": "Параметрлерді толтырып, «Учаскеге ЖИ-талдау жүргізу» батырмасын басыңыз.",
        "assistant_title": "LANDVISION ЖИ-ассистенті",
        "assistant_intro": "Учаске, нормалар немесе құрылыс нұсқалары туралы мәтінмен немесе дауыспен сұраңыз. Ассистент учаске параметрлерін және соңғы талдауды ескереді.",
        "assistant_no_key": "Ассистентті қосу үшін бүйір панельде Google Gemini API кілтін енгізіңіз.",
        "assistant_ph": "Учаске, ҚНжЕ, өтелу мерзімі туралы сұраңыз...",
        "assistant_thinking": "Ассистент ойланып жатыр...",
        "assistant_clear": "🗑️ Чатты тазалау",
        "err_key": "Авторизация сәтсіз: Google Gemini API кілтін тексеріңіз.",
        "err_quota": "API сұраныс лимиті асып кетті. Бір минут күтіп, қайталаңыз.",
        "err_net": "ЖИ қызметімен байланыс жоқ. Интернетті тексеріп, қайталаңыз.",
        "err_generic": "Ассистент уақытша қолжетімсіз. Қайта көріңіз.",
        "err_empty": "ЖИ бос жауап қайтарды. Сұрақты басқаша қойыңыз.",
        "voice_title": "🎤 Дауыспен енгізу",
        "voice_hint": "Микрофонды басып, сұрағыңызды айтып, жазуды тоқтатыңыз.",
        "voice_unsupported": "Бұл Streamlit нұсқасында дауыспен енгізу жоқ (1.39+ керек). requirements.txt ішінде streamlit нұсқасын жаңартыңыз.",
        "voice_transcribing": "Сөйлеуді тануда...",
        "voice_fail": "Сөйлеуді тану мүмкін болмады. Қайта көріңіз.",
        "voice_speak": "🔊 Жауапты дауыспен оқу",
        "voice_stop": "⏹ Тоқтату",
        "voice_tts_note": "Дауыспен оқу браузер арқылы жұмыс істейді. Қазақ тілінің дауысы құрылғыда болмауы мүмкін.",
        "key_secret": "🔐 API кілті Secrets арқылы қосылған",
    },
    "English": {
        "tab_analysis": "📊 Plot Analysis",
        "tab_assistant": "🤖 AI Assistant",
        "loc_mode_label": "How to specify the location",
        "loc_mode_list": "Pick a district",
        "loc_mode_custom": "Own address / coordinates",
        "custom_address_label": "Address or place name",
        "custom_address_ph": "E.g.: Samal-2 microdistrict, bldg 15",
        "lat_label": "Latitude",
        "lon_label": "Longitude",
        "custom_loc_default": "Selected point ({lat:.4f}, {lon:.4f})",
        "cadastral_ph": "E.g.: 20-313-029-142",
        "cad_ok": "Cadastral number format looks valid: {num}",
        "cad_bad": "Invalid format. Expected something like 20-313-029-142 (4 groups of digits separated by hyphens).",
        "cad_note": "Only the format is checked. The prototype does not verify the number against the official registry (egov.kz).",
        "other_opt": "Other (enter manually)",
        "zoning_other_label": "Enter the land use manually",
        "neighbors_extra_label": "Other surroundings (optional)",
        "notes_label": "Notes for the analysis (optional)",
        "notes_ph": "E.g.: need 20 parking spaces, no food service",
        "crime_label": "Crime level in the area",
        "crime_auto": "Auto (by district)",
        "crime_levels": ["Low", "Medium", "Elevated"],
        "crime_unknown": "No data",
        "crime_metric": "Crime level",
        "crime_demo_note": "⚠️ Demo estimate for the prototype, not official statistics. Connect official statistics (qamqor.gov.kz) for real data.",
        "crime_live_note": "Source: KPSSU (gis.kgp.kz). Registered offenses within {radius} m in {year}: {count}. The level is relative to the average of 5 reference points in Almaty.",
        "crime_live_fail": "KPSSU data is currently unavailable, a demo estimate is shown.",
        "map_caption": "Map point: {lat:.4f}, {lon:.4f}",
        "result_hint": "Fill in the parameters and press “Run AI Plot Analysis”.",
        "assistant_title": "LANDVISION AI Assistant",
        "assistant_intro": "Ask about the plot, regulations or development options — by text or voice. The assistant takes the plot parameters and the latest analysis into account.",
        "assistant_no_key": "Enter your Google Gemini API Key in the sidebar to enable the assistant.",
        "assistant_ph": "Ask about the plot, SNiP, payback...",
        "assistant_thinking": "The assistant is thinking...",
        "assistant_clear": "🗑️ Clear chat",
        "err_key": "Authorization failed: please check your Google Gemini API key.",
        "err_quota": "API rate limit exceeded. Wait a minute and try again.",
        "err_net": "Cannot reach the AI service. Check your connection and try again.",
        "err_generic": "The assistant is temporarily unavailable. Please try again.",
        "err_empty": "The AI returned an empty answer. Please rephrase your question.",
        "voice_title": "🎤 Voice input",
        "voice_hint": "Press the microphone, speak your question, then stop recording.",
        "voice_unsupported": "Voice input is not available in this Streamlit version (1.39+ required). Upgrade streamlit in requirements.txt.",
        "voice_transcribing": "Recognizing speech...",
        "voice_fail": "Could not recognize the speech. Please try again.",
        "voice_speak": "🔊 Read answer aloud",
        "voice_stop": "⏹ Stop",
        "voice_tts_note": "Read-aloud uses your browser. A Kazakh voice may be missing on your device.",
        "key_secret": "🔐 API key connected via Secrets",
    },
}
for _lang_name, _extra in TR_NEW.items():
    TR[_lang_name].update(_extra)

# --- Константы ---
# Координаты районов (индекс совпадает с t["districts"])
COORDS_LIST = [
    [43.1995, 76.8850],  # Орбита-3
    [43.2530, 76.9270],  # Толе би / Байтурсынова
    [43.2350, 76.9570],  # Достык
    [43.2250, 76.8420],  # Аксай-4
    [43.2180, 76.7950],  # Калкаман
]
DEFAULT_LAT, DEFAULT_LON = 43.2380, 76.9450

# ДЕМО-ОЦЕНКА уровня преступности по районам (0 = низкий, 1 = средний, 2 = повышенный).
# Это условные значения для прототипа, НЕ официальная статистика.
# Замените их данными из официальной статистики (qamqor.gov.kz), когда они будут готовы.
CRIME_DEMO = [1, 2, 1, 1, 0]
CRIME_EN = ["low", "medium", "elevated"]
CRIME_COLORS = ["#16A34A", "#F59E0B", "#DC2626"]

# Цепочка моделей Gemini: если первая недоступна (снята с поддержки), пробуем следующую.
# Свою модель можно задать в Secrets: GEMINI_MODEL = "..."
_models = [get_secret("GEMINI_MODEL", ""), "gemini-flash-latest", "gemini-2.5-flash", "gemini-3.5-flash"]
MODEL_CHAIN = []
for _m in _models:
    if _m and _m not in MODEL_CHAIN:
        MODEL_CHAIN.append(_m)

LANG_CODES = {"Русский": "ru-RU", "Қазақша": "kk-KZ", "English": "en-US"}


# --- Кадастровый номер ---
def normalize_cadastral(raw):
    """Возвращает (нормализованный_номер, статус): 'empty' | 'ok' | 'bad'.
    Формат: 4 группы цифр, например 20-313-029-142 (проверяется только формат)."""
    raw = (raw or "").strip()
    if not raw:
        return "", "empty"
    parts = [p for p in re.split(r"[\s\-./:]+", raw) if p]
    if len(parts) == 4 and all(p.isdigit() for p in parts):
        a, b, c, d = parts
        if len(a) == 2 and len(b) in (2, 3) and len(c) == 3 and len(d) in (2, 3, 4):
            return f"{a}-{b}-{c}-{d}", "ok"
        return raw, "bad"
    if len(parts) == 1 and parts[0].isdigit() and len(parts[0]) in (11, 12):
        s = parts[0]
        return f"{s[:2]}-{s[2:5]}-{s[5:8]}-{s[8:]}", "ok"
    return raw, "bad"


# --- Работа с Gemini ---
class AIError(Exception):
    def __init__(self, kind, detail=""):
        super().__init__(detail)
        self.kind = kind
        self.detail = detail


def _classify(exc):
    s = str(exc).lower()
    if any(k in s for k in ("api key", "api_key", "permission_denied", "unauthenticated", "401", "403")):
        return "key"
    if any(k in s for k in ("429", "quota", "resource_exhausted", "rate limit")):
        return "quota"
    if any(k in s for k in ("404", "not found", "not_found", "no longer available", "deprecated")):
        return "model"
    if any(k in s for k in ("connection", "timeout", "timed out", "network", "unavailable", "503", "dns")):
        return "net"
    return "other"


def ai_error_msg(kind, t):
    return {
        "key": t["err_key"],
        "quota": t["err_quota"],
        "net": t["err_net"],
        "empty": t["err_empty"],
    }.get(kind, t["err_generic"])


def gemini_generate(api_key, contents, system_instruction=None):
    """Запрос к Gemini с запасными моделями. При ошибке бросает AIError (приложение не падает)."""
    try:
        client = genai.Client(api_key=api_key)
    except Exception as exc:
        raise AIError(_classify(exc), str(exc))
    last = AIError("other")
    for model in MODEL_CHAIN:
        try:
            cfg = types.GenerateContentConfig(system_instruction=system_instruction) if system_instruction else None
            resp = client.models.generate_content(model=model, contents=contents, config=cfg)
            text = (getattr(resp, "text", None) or "").strip()
            if not text:
                raise AIError("empty")
            return text
        except AIError:
            raise
        except Exception as exc:
            kind = _classify(exc)
            last = AIError(kind, str(exc))
            if kind in ("key", "quota", "net"):
                raise last
            continue  # модель недоступна или другая ошибка: пробуем следующую
    raise last


def history_to_contents(history):
    out = []
    for m in history[-20:]:
        role = "user" if m["role"] == "user" else "model"
        out.append(types.Content(role=role, parts=[types.Part(text=m["content"])]))
    return out


def transcribe_audio(api_key, audio_bytes, mime):
    contents = [types.Content(role="user", parts=[
        types.Part.from_bytes(data=audio_bytes, mime_type=mime or "audio/wav"),
        types.Part(text="Transcribe this speech exactly as spoken (it may be Russian, Kazakh or English). "
                        "Return only the transcription text, nothing else."),
    ])]
    return gemini_generate(api_key, contents)


def build_assistant_system(lang, ctx, report_text):
    report_part = (report_text or "No analysis has been run yet.")[:6000]
    return f"""You are the LANDVISION AI assistant, an expert in urban planning, construction and real estate
development in Kazakhstan (mainly Almaty).
Rules:
- Reply in the language the user writes in. If unclear, use {lang}.
- Be concise and practical (up to ~200 words unless asked for more). Use short lists when helpful.
- Use the plot context below. Do NOT invent official data (cadastral records, exact prices, crime statistics).
  If a number is a rough estimate, say so and suggest checking official sources (egov.kz, the local akimat, qamqor.gov.kz).
- This is not legal or financial advice; recommend a licensed specialist for final decisions.
- Stay on topic: land plots, zoning, construction, investment and the LANDVISION system.

Plot context:
- Location: {ctx['district']}
- Cadastral number: {ctx['cadastral'] or 'not provided'}
- Area: {ctx['area_sqm']} m2
- Zoning / purpose: {ctx['zoning']}
- Budget: {ctx['budget']} million KZT
- Surroundings: {ctx['neighbors']}
- Crime level (rough demo estimate, NOT official statistics): {ctx['crime']}

Latest analysis report:
{report_part}
"""


# --- Озвучка ответа (средствами браузера) ---
def detect_lang_code(text, default):
    if re.search(r"[әғқңөұүһіӘҒҚҢӨҰҮҺІ]", text):
        return "kk-KZ"
    if re.search(r"[а-яА-ЯёЁ]", text):
        return "ru-RU"
    if re.search(r"[a-zA-Z]", text):
        return "en-US"
    return default


TTS_TEMPLATE = """
<div style="display:flex;gap:8px;font-family:Arial,sans-serif;">
  <button id="sp" style="padding:8px 14px;border:none;border-radius:10px;background:#0F766E;color:#fff;font-weight:600;cursor:pointer;">__SPEAK__</button>
  <button id="st" style="padding:8px 14px;border:1px solid #0F766E;border-radius:10px;background:#fff;color:#0F766E;font-weight:600;cursor:pointer;">__STOP__</button>
</div>
<script>
  const text = __TEXT__;
  const code = "__LANG__";
  function pickVoice(prefix) {
    const vs = window.speechSynthesis.getVoices();
    return vs.find(v => v.lang.toLowerCase().startsWith(prefix)) || null;
  }
  document.getElementById("sp").onclick = function () {
    window.speechSynthesis.cancel();
    let prefix = code.slice(0, 2).toLowerCase();
    let voice = pickVoice(prefix);
    let lang = code;
    if (!voice && prefix === "kk") { lang = "ru-RU"; voice = pickVoice("ru"); }
    const u = new SpeechSynthesisUtterance(text);
    u.lang = lang;
    if (voice) u.voice = voice;
    window.speechSynthesis.speak(u);
  };
  document.getElementById("st").onclick = function () { window.speechSynthesis.cancel(); };
</script>
"""


def tts_buttons(text, default_code, t):
    clean = re.sub(r"[#*_`>|]", "", text)
    clean = re.sub(r"\s+", " ", clean).strip()[:3000]
    payload = json.dumps(clean, ensure_ascii=False).replace("</", "<\\/")
    code = detect_lang_code(clean, default_code)
    page = (TTS_TEMPLATE
            .replace("__SPEAK__", html_lib.escape(t["voice_speak"]))
            .replace("__STOP__", html_lib.escape(t["voice_stop"]))
            .replace("__TEXT__", payload)
            .replace("__LANG__", code))
    components.html(page, height=52)



# --- Дополнительные переводы (новые функции: адрес, кадастр, контур, 3D-риски) ---
TR2 = {
    "Русский": {
        "loc_mode_label": "Как определить участок на карте",
        "loc_modes": ["📍 Район из списка", "🏠 Свой адрес", "🔎 Кадастровый номер", "📐 Координаты"],
        "address_label": "Адрес участка",
        "address_ph": "например: пр. Аль-Фараби 77/7  или  43.2220, 76.8512",
        "address_btn": "Найти на карте",
        "address_pick": "Найдено несколько вариантов — выберите нужный",
        "address_found": "Найдено: {label}",
        "address_none": "Адрес не найден. Уточните запрос (улица, номер дома) или введите координаты «широта, долгота».",
        "address_err": "Сервис поиска адресов сейчас недоступен ({err}). Попробуйте позже.",
        "address_wait": "Введите адрес и нажмите «Найти на карте». Пока показан выбранный район.",
        "cad_btn": "Найти участок",
        "cad_bad": "Неверный формат. Ожидается вид XX-XXX-XXX-XXX, например 20-313-029-142.",
        "cad_found": "Участок {cn} найден (источник: {src}).",
        "cad_not_found": "Номер {cn} не найден в подключённых источниках. У Публичной кадастровой карты РК (map.gov4c.kz/egkn) нет открытого API, поэтому подключите свою базу кадастровых номеров (CSV/GeoJSON) ниже, найдите участок по адресу или обведите его на карте вручную.",
        "cad_wait": "Введите кадастровый номер и нажмите «Найти участок». Пока показан выбранный район.",
        "cad_src_local": "локальная база",
        "cad_src_api": "внешний API",
        "cad_api_err": "Внешний кадастровый сервис не ответил: {err}",
        "cad_db_title": "⚙️ Источник кадастровых данных (база / API)",
        "cad_db_help": "CSV: колонки cadastral, lat, lon (необязательно area_sotka). GeoJSON: поле cadastral_number + геометрия участка. Файл cadastre.csv рядом с app.py подхватывается автоматически.",
        "cad_upload": "Загрузить базу участков (CSV / GeoJSON)",
        "cad_template": "⬇️ Шаблон CSV",
        "cad_endpoint": "URL кадастрового API (необязательно, {cn} — место для номера)",
        "map_tab_plot": "🗺️ Карта и контур участка",
        "map_tab_3d": "🧊 3D-карта рисков",
        "map_base_osm": "Схема",
        "map_base_sat": "Спутник",
        "draw_hint": "✏️ Чтобы обвести участок, используйте инструменты слева на карте (многоугольник или прямоугольник). Слой «Спутник» — в правом верхнем углу.",
        "plot_title": "Контур участка",
        "plot_area": "Площадь контура",
        "plot_area_unit": "соток",
        "plot_perim": "Периметр",
        "plot_use": "✅ Использовать эту площадь в анализе",
        "plot_clear": "🗑️ Очистить контур",
        "plot_none": "Контур не задан. Обведите участок на карте — площадь и периметр посчитаются автоматически.",
        "risk_layers_label": "Что показывать на 3D-карте",
        "risk_layers": ["Всё вместе", "🔴 Только преступность", "🟣 Только сейсмика"],
        "risk_only_high": "Показать только наиболее опасные зоны (индекс ≥ 7)",
        "risk_demo_warn": "⚠️ Встроенные данные — **демонстрационные** (ориентировочная модель), это не официальная статистика. Для реальных данных загрузите свои CSV ниже (колонки: lat, lon, score 1–10, name).",
        "risk_upload_title": "📂 Загрузить свои данные рисков",
        "risk_upload_crime": "Преступность (CSV: lat, lon, score, name)",
        "risk_upload_seis": "Сейсмика (CSV: lat, lon, score, name)",
        "risk_legend_crime": "Очаги преступности (красный: чем выше столб — тем выше риск)",
        "risk_legend_seis": "Сейсмический риск (фиолетовые ячейки: чем выше и темнее — тем опаснее)",
        "risk_legend_fault": "Зона разлома (ориентировочно)",
        "risk_legend_plot": "Ваш участок (зелёный)",
        "risk_kind_crime": "Криминальный индекс",
        "risk_kind_seis": "Сейсмический индекс",
        "risk_kind_plot": "Выбранный участок",
        "risk_fault_name": "Заилийский разлом (приблиз.)",
        "risk_at_plot": "Риски в точке выбранного участка",
        "risk_m_seis": "Сейсмический индекс",
        "risk_m_crime": "Криминальный индекс",
        "risk_scale": "из 10",
        "risk_data_err": "Не удалось прочитать файл: {err}",
        "risk_tip": "Управление 3D: ЛКМ — сдвиг, ПКМ (или Ctrl + мышь) — наклон и поворот, колесо — масштаб.",
        "loc_district_fallback": "Показан центр выбранного района.",
    },
    "Қазақша": {
        "loc_mode_label": "Учаскені картада қалай анықтау керек",
        "loc_modes": ["📍 Тізімнен аудан", "🏠 Өз мекенжайым", "🔎 Кадастрлық нөмір", "📐 Координаттар"],
        "address_label": "Учаске мекенжайы",
        "address_ph": "мысалы: Әл-Фараби даңғ. 77/7  немесе  43.2220, 76.8512",
        "address_btn": "Картадан табу",
        "address_pick": "Бірнеше нұсқа табылды — қажеттісін таңдаңыз",
        "address_found": "Табылды: {label}",
        "address_none": "Мекенжай табылмады. Сұранысты нақтылаңыз (көше, үй нөмірі) немесе «ендік, бойлық» координаталарын енгізіңіз.",
        "address_err": "Мекенжай іздеу қызметі қазір қолжетімсіз ({err}). Кейінірек қайталап көріңіз.",
        "address_wait": "Мекенжайды енгізіп, «Картадан табу» батырмасын басыңыз. Әзірге таңдалған аудан көрсетілген.",
        "cad_btn": "Учаскені іздеу",
        "cad_bad": "Пішімі қате. XX-XXX-XXX-XXX түрінде болуы тиіс, мысалы 20-313-029-142.",
        "cad_found": "{cn} учаскесі табылды (дереккөз: {src}).",
        "cad_not_found": "{cn} нөмірі қосылған дереккөздерде табылмады. ҚР Жария кадастрлық картасының (map.gov4c.kz/egkn) ашық API-ы жоқ, сондықтан төменде өз кадастрлық нөмірлер базаңызды (CSV/GeoJSON) қосыңыз, учаскені мекенжай бойынша табыңыз немесе картада қолмен белгілеңіз.",
        "cad_wait": "Кадастрлық нөмірді енгізіп, «Учаскені іздеу» батырмасын басыңыз. Әзірге таңдалған аудан көрсетілген.",
        "cad_src_local": "жергілікті база",
        "cad_src_api": "сыртқы API",
        "cad_api_err": "Сыртқы кадастрлық қызмет жауап бермеді: {err}",
        "cad_db_title": "⚙️ Кадастрлық дерек көзі (база / API)",
        "cad_db_help": "CSV: cadastral, lat, lon бағандары (area_sotka міндетті емес). GeoJSON: cadastral_number өрісі + учаске геометриясы. app.py жанындағы cadastre.csv файлы автоматты түрде оқылады.",
        "cad_upload": "Учаскелер базасын жүктеу (CSV / GeoJSON)",
        "cad_template": "⬇️ CSV үлгісі",
        "cad_endpoint": "Кадастрлық API URL (міндетті емес, {cn} — нөмір орны)",
        "map_tab_plot": "🗺️ Карта және учаске контуры",
        "map_tab_3d": "🧊 Тәуекелдердің 3D картасы",
        "map_base_osm": "Сызба",
        "map_base_sat": "Спутник",
        "draw_hint": "✏️ Учаскені белгілеу үшін картаның сол жағындағы құралдарды (көпбұрыш немесе тікбұрыш) пайдаланыңыз. «Спутник» қабаты — оң жақ жоғарғы бұрышта.",
        "plot_title": "Учаске контуры",
        "plot_area": "Контур ауданы",
        "plot_area_unit": "сотық",
        "plot_perim": "Периметр",
        "plot_use": "✅ Осы ауданды талдауда қолдану",
        "plot_clear": "🗑️ Контурды тазарту",
        "plot_none": "Контур берілмеген. Учаскені картада белгілеңіз — аудан мен периметр автоматты түрде есептеледі.",
        "risk_layers_label": "3D картада нені көрсету керек",
        "risk_layers": ["Барлығы бірге", "🔴 Тек қылмыс", "🟣 Тек сейсмика"],
        "risk_only_high": "Тек ең қауіпті аймақтарды көрсету (индекс ≥ 7)",
        "risk_demo_warn": "⚠️ Кіріктірілген деректер — **демонстрациялық** (шамамен жасалған модель), ресми статистика емес. Нақты деректер үшін төменде өз CSV файлдарыңызды жүктеңіз (бағандар: lat, lon, score 1–10, name).",
        "risk_upload_title": "📂 Өз тәуекел деректеріңізді жүктеу",
        "risk_upload_crime": "Қылмыс (CSV: lat, lon, score, name)",
        "risk_upload_seis": "Сейсмика (CSV: lat, lon, score, name)",
        "risk_legend_crime": "Қылмыс ошақтары (қызыл: баған биік болған сайын қауіп жоғары)",
        "risk_legend_seis": "Сейсмикалық тәуекел (күлгін ұяшықтар: биік әрі қою болған сайын қауіптірек)",
        "risk_legend_fault": "Жарылым аймағы (шамамен)",
        "risk_legend_plot": "Сіздің учаскеңіз (жасыл)",
        "risk_kind_crime": "Қылмыс индексі",
        "risk_kind_seis": "Сейсмикалық индекс",
        "risk_kind_plot": "Таңдалған учаске",
        "risk_fault_name": "Іле Алатауы жарылымы (шамамен)",
        "risk_at_plot": "Таңдалған учаске нүктесіндегі тәуекелдер",
        "risk_m_seis": "Сейсмикалық индекс",
        "risk_m_crime": "Қылмыс индексі",
        "risk_scale": "10-нан",
        "risk_data_err": "Файлды оқу мүмкін болмады: {err}",
        "risk_tip": "3D басқару: СПБ — жылжыту, ОПБ (немесе Ctrl + тінтуір) — еңкейту және бұру, дөңгелек — масштаб.",
        "loc_district_fallback": "Таңдалған ауданның орталығы көрсетілген.",
    },
    "English": {
        "loc_mode_label": "How to locate the plot on the map",
        "loc_modes": ["📍 District from list", "🏠 Custom address", "🔎 Cadastral number", "📐 Coordinates"],
        "address_label": "Plot address",
        "address_ph": "e.g.: Al-Farabi ave 77/7  or  43.2220, 76.8512",
        "address_btn": "Find on map",
        "address_pick": "Several matches found — pick the right one",
        "address_found": "Found: {label}",
        "address_none": "Address not found. Refine the query (street, house number) or enter coordinates as “lat, lon”.",
        "address_err": "The address search service is unavailable right now ({err}). Please try again later.",
        "address_wait": "Enter an address and press “Find on map”. The selected district is shown meanwhile.",
        "cad_btn": "Find plot",
        "cad_bad": "Invalid format. Expected XX-XXX-XXX-XXX, e.g. 20-313-029-142.",
        "cad_found": "Plot {cn} found (source: {src}).",
        "cad_not_found": "Number {cn} was not found in the connected sources. The Public Cadastral Map of Kazakhstan (map.gov4c.kz/egkn) has no open API, so connect your own cadastral database (CSV/GeoJSON) below, find the plot by address, or outline it manually on the map.",
        "cad_wait": "Enter a cadastral number and press “Find plot”. The selected district is shown meanwhile.",
        "cad_src_local": "local database",
        "cad_src_api": "external API",
        "cad_api_err": "The external cadastral service did not respond: {err}",
        "cad_db_title": "⚙️ Cadastral data source (database / API)",
        "cad_db_help": "CSV: columns cadastral, lat, lon (optional area_sotka). GeoJSON: cadastral_number property + plot geometry. A cadastre.csv file next to app.py is picked up automatically.",
        "cad_upload": "Upload plot database (CSV / GeoJSON)",
        "cad_template": "⬇️ CSV template",
        "cad_endpoint": "Cadastral API URL (optional, {cn} is the number placeholder)",
        "map_tab_plot": "🗺️ Map & plot outline",
        "map_tab_3d": "🧊 3D risk map",
        "map_base_osm": "Map",
        "map_base_sat": "Satellite",
        "draw_hint": "✏️ To outline the plot, use the tools on the left of the map (polygon or rectangle). The “Satellite” layer is in the top-right corner.",
        "plot_title": "Plot outline",
        "plot_area": "Outline area",
        "plot_area_unit": "sotka",
        "plot_perim": "Perimeter",
        "plot_use": "✅ Use this area in the analysis",
        "plot_clear": "🗑️ Clear outline",
        "plot_none": "No outline yet. Draw the plot on the map — area and perimeter are calculated automatically.",
        "risk_layers_label": "What to show on the 3D map",
        "risk_layers": ["Everything", "🔴 Crime only", "🟣 Seismic only"],
        "risk_only_high": "Show only the most dangerous zones (index ≥ 7)",
        "risk_demo_warn": "⚠️ Built-in data is **demonstration only** (an approximate model), not official statistics. To use real data, upload your own CSVs below (columns: lat, lon, score 1–10, name).",
        "risk_upload_title": "📂 Upload your own risk data",
        "risk_upload_crime": "Crime (CSV: lat, lon, score, name)",
        "risk_upload_seis": "Seismic (CSV: lat, lon, score, name)",
        "risk_legend_crime": "Crime hotspots (red: taller column = higher risk)",
        "risk_legend_seis": "Seismic risk (purple cells: taller and darker = more dangerous)",
        "risk_legend_fault": "Fault zone (approximate)",
        "risk_legend_plot": "Your plot (green)",
        "risk_kind_crime": "Crime index",
        "risk_kind_seis": "Seismic index",
        "risk_kind_plot": "Selected plot",
        "risk_fault_name": "Zailiysky fault (approx.)",
        "risk_at_plot": "Risks at the selected plot",
        "risk_m_seis": "Seismic index",
        "risk_m_crime": "Crime index",
        "risk_scale": "out of 10",
        "risk_data_err": "Could not read the file: {err}",
        "risk_tip": "3D controls: left-drag — pan, right-drag (or Ctrl + drag) — tilt & rotate, wheel — zoom.",
        "loc_district_fallback": "Showing the centre of the selected district.",
    },
}
for _lang_name2, _extra2 in TR2.items():
    TR[_lang_name2].update(_extra2)


APP_DIR = Path(__file__).resolve().parent
HEADERS = {"User-Agent": "LANDVISION-prototype/2.0 (Streamlit; educational project)"}
ss = st.session_state

ss.setdefault("area_sotka", 12.0)
ss.setdefault("plot_poly", None)      # контур участка: [[lat, lon], ...]
ss.setdefault("poly_src", None)       # "draw" (нарисован) или "cad" (из кадастровой базы)
ss.setdefault("map_ver", 0)
ss.setdefault("geo_addr", None)
ss.setdefault("geo_cad", None)

# ---------- Геометрия ----------
def _xy(lat, lon, lat0):
    R = 6371008.8
    return (math.radians(lon) * R * math.cos(math.radians(lat0)), math.radians(lat) * R)


def poly_metrics(ring):
    """Площадь (м²) и периметр (м) контура [[lat, lon], ...]."""
    pts = ring[:-1] if len(ring) > 1 and ring[0] == ring[-1] else ring
    if len(pts) < 3:
        return 0.0, 0.0
    lat0 = sum(p[0] for p in pts) / len(pts)
    xy = [_xy(la, lo, lat0) for la, lo in pts]
    nxt = xy[1:] + xy[:1]
    area = abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(xy, nxt))) / 2
    perim = sum(math.dist(a, b) for a, b in zip(xy, nxt))
    return area, perim


def ring_center(ring):
    pts = ring[:-1] if len(ring) > 1 and ring[0] == ring[-1] else ring
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)


def dist_to_path_km(lat, lon, path):
    """Расстояние от точки до ломаной линии path=[(lat, lon), ...] в км."""
    x, y = _xy(lat, lon, lat)
    best = 1e12
    for (la1, lo1), (la2, lo2) in zip(path, path[1:]):
        x1, y1 = _xy(la1, lo1, lat)
        x2, y2 = _xy(la2, lo2, lat)
        dx, dy = x2 - x1, y2 - y1
        L = dx * dx + dy * dy
        u = 0 if L == 0 else max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / L))
        best = min(best, math.hypot(x - (x1 + u * dx), y - (y1 + u * dy)))
    return best / 1000


# ---------- Поиск по адресу (OpenStreetMap Nominatim) ----------
@st.cache_data(ttl=3600, show_spinner=False)
def _nominatim(q):
    params = {
        "q": q, "format": "jsonv2", "limit": 5, "countrycodes": "kz",
        "accept-language": "ru",
        "viewbox": "76.65,43.45,77.20,43.05",  # смещение выдачи в сторону Алматы
    }
    r = requests.get("https://nominatim.openstreetmap.org/search", params=params, headers=HEADERS, timeout=10)
    r.raise_for_status()
    return [{"lat": float(x["lat"]), "lon": float(x["lon"]), "label": x["display_name"]} for x in r.json()]


def geocode_address(query):
    """Возвращает (список результатов, текст ошибки)."""
    q = query.strip()
    m = re.match(r"^\s*(-?\d{1,2}[.,]\d+)\s*[;,\s]\s*(-?\d{1,3}[.,]\d+)\s*$", q)
    if m:  # введены координаты «широта, долгота»
        la, lo = float(m.group(1).replace(",", ".")), float(m.group(2).replace(",", "."))
        return [{"lat": la, "lon": lo, "label": f"{la:.5f}, {lo:.5f}"}], None
    try:
        if re.search(r"алмат|almat", q, re.I):
            res = _nominatim(q)
        else:
            res = _nominatim(q + ", Алматы") or _nominatim(q)
        return res, None
    except Exception as e:
        return [], str(e)


# ---------- Кадастровый номер ----------
CAD_KEYS = ["cadastral", "cadastral_number", "cadastre", "cad_number", "cn", "kad_nomer",
            "kadastr", "кадастровый номер", "кадастровый_номер", "кадастровыйномер"]


def norm_cn(s):
    num, status = normalize_cadastral(s)
    return num if status == "ok" else None


def _geom_entry(geom):
    """GeoJSON-геометрия -> {lat, lon, poly}. Координаты GeoJSON: [lon, lat]."""
    if not geom:
        return None
    gt, co = geom.get("type"), geom.get("coordinates")
    try:
        if gt == "Point":
            return {"lat": co[1], "lon": co[0], "poly": None}
        if gt == "MultiPolygon":
            co, gt = co[0], "Polygon"
        if gt == "Polygon":
            ring = [[p[1], p[0]] for p in co[0]]
            la, lo = ring_center(ring)
            return {"lat": la, "lon": lo, "poly": ring}
    except Exception:
        return None
    return None


@st.cache_data(show_spinner=False)
def build_registry(data: bytes, filename: str):
    """Читает CSV/GeoJSON с кадастровыми номерами -> {номер: {lat, lon, poly, label, area_sotka}}."""
    reg = {}
    if filename.lower().endswith((".geojson", ".json")):
        gj = json.loads(data.decode("utf-8-sig"))
        feats = gj.get("features", []) if gj.get("type") == "FeatureCollection" else [gj]
        for f in feats:
            props = {str(k).strip().lower(): v for k, v in (f.get("properties") or {}).items()}
            raw = next((props[k] for k in CAD_KEYS if k in props), None)
            cn, ent = (norm_cn(raw) if raw else None), _geom_entry(f.get("geometry"))
            if cn and ent:
                ent["label"] = str(props.get("address") or props.get("адрес") or cn)
                ent["area_sotka"] = None
                reg[cn] = ent
    else:
        df = pd.read_csv(io.BytesIO(data), sep=None, engine="python", encoding="utf-8-sig", dtype=str)
        df.columns = [c.strip().lower() for c in df.columns]
        cn_col = next((c for c in df.columns if c in CAD_KEYS), df.columns[0])
        for _, r in df.iterrows():
            cn = norm_cn(r[cn_col])
            try:
                la = float(str(r["lat"]).replace(",", "."))
                lo = float(str(r["lon"]).replace(",", "."))
            except Exception:
                continue
            if not cn:
                continue
            try:
                area = float(str(r.get("area_sotka")).replace(",", "."))
            except Exception:
                area = None
            addr = r.get("address")
            reg[cn] = {"lat": la, "lon": lo, "poly": None, "area_sotka": area,
                       "label": str(addr) if isinstance(addr, str) and addr else cn}
    return reg


def _entry_from_json(data):
    """Достаёт координаты из ответа внешнего API (GeoJSON или JSON с lat/lon)."""
    if isinstance(data, dict):
        if data.get("type") == "FeatureCollection" and data.get("features"):
            return _geom_entry(data["features"][0].get("geometry"))
        if data.get("type") == "Feature":
            return _geom_entry(data.get("geometry"))
        if data.get("type") in ("Point", "Polygon", "MultiPolygon"):
            return _geom_entry(data)
        lat = next((data[k] for k in ("lat", "latitude") if k in data), None)
        lon = next((data[k] for k in ("lon", "lng", "longitude") if k in data), None)
        if lat is not None and lon is not None:
            return {"lat": float(lat), "lon": float(lon), "poly": None}
        for v in data.values():
            if isinstance(v, (dict, list)):
                e = _entry_from_json(v)
                if e:
                    return e
    elif isinstance(data, list):
        for v in data:
            e = _entry_from_json(v)
            if e:
                return e
    return None


def find_cadastral(cn):
    """Ищет участок: 1) локальная база / загруженный файл, 2) внешний API. -> (entry, src, error)."""
    reg = {}
    local = APP_DIR / "cadastre.csv"
    if local.exists():
        reg.update(build_registry(local.read_bytes(), local.name))
    up = ss.get("cad_file")
    if up is not None:
        try:
            reg.update(build_registry(up.getvalue(), up.name))
        except Exception as e:
            return None, None, str(e)
    if cn in reg:
        return dict(reg[cn]), "local", None
    ep = (ss.get("cad_endpoint") or "").strip()
    if ep:
        try:
            r = requests.get(ep.replace("{cn}", quote(cn)), headers=HEADERS, timeout=10)
            r.raise_for_status()
            e = _entry_from_json(r.json())
            if e:
                e.setdefault("label", cn)
                e.setdefault("area_sotka", None)
                return e, "api", None
        except Exception as ex:
            return None, None, str(ex)
    return None, None, None


# ---------- Данные рисков (ДЕМО-модель; заменяются своими CSV) ----------
# Приблизительная трасса Заилийского разлома вдоль предгорий (для демонстрации)
FAULT_PATH = [(43.172, 76.70), (43.178, 76.80), (43.185, 76.90), (43.178, 77.00), (43.165, 77.10)]
CRIME_SPOTS = [  # (id, lat, lon, индекс 1–10) — условные демонстрационные очаги
    ("K1", 43.2430, 76.9100, 8.0), ("K2", 43.2600, 76.9500, 9.0), ("K3", 43.2750, 76.8700, 6.5),
    ("K4", 43.2300, 76.8300, 7.0), ("K5", 43.2050, 76.9300, 5.0), ("K6", 43.2900, 76.9200, 6.0),
    ("K7", 43.2200, 77.0000, 5.5), ("K8", 43.3000, 76.8300, 4.5), ("K9", 43.2500, 76.7800, 7.5),
]
CELL_DLAT, CELL_DLON = 0.012, 0.0165  # размер ячейки сетки ≈ 1.3 × 1.3 км


def seismic_model(lat, lon):
    d = dist_to_path_km(lat, lon, FAULT_PATH)
    return round(max(1.0, min(10.0, 10 * math.exp(-d / 7))), 1)


@st.cache_data(show_spinner=False)
def demo_seismic():
    rows = []
    for i in range(19):
        for j in range(28):
            la, lo = 43.14 + i * CELL_DLAT, 76.72 + j * CELL_DLON
            rows.append({"lat": la, "lon": lo, "score": seismic_model(la, lo), "name": "S"})
    return pd.DataFrame(rows)


@st.cache_data(show_spinner=False)
def demo_crime():
    return pd.DataFrame(CRIME_SPOTS, columns=["name", "lat", "lon", "score"])


def read_points(upload):
    df = pd.read_csv(io.BytesIO(upload.getvalue()), sep=None, engine="python", encoding="utf-8-sig")
    df.columns = [c.strip().lower() for c in df.columns]
    for c in ("lat", "lon"):
        df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", "."), errors="coerce")
    df["score"] = pd.to_numeric(df["score"].astype(str).str.replace(",", "."), errors="coerce").clip(1, 10)
    if "name" not in df.columns:
        df["name"] = ""
    return df.dropna(subset=["lat", "lon", "score"])[["name", "lat", "lon", "score"]].reset_index(drop=True)


def lerp_color(c0, c1, f, alpha=255):
    f = max(0.0, min(1.0, f))
    return [int(c0[i] + (c1[i] - c0[i]) * f) for i in range(3)] + [alpha]


SEIS_C0, SEIS_C1 = (221, 214, 254), (88, 28, 135)   # светло-сиреневый -> тёмно-фиолетовый
CRIME_C0, CRIME_C1 = (253, 186, 116), (185, 28, 28)  # оранжевый -> тёмно-красный


def nearest_score(df, lat, lon):
    d = np.hypot((df["lon"] - lon) * 81.2, (df["lat"] - lat) * 111.2)
    return float(df.loc[d.idxmin(), "score"])


def crime_at(df, lat, lon):
    d = np.hypot((df["lon"] - lon) * 81.2, (df["lat"] - lat) * 111.2)
    return float((df["score"] * np.exp(-d / 1.5)).max())



# --- Данные КПСиСУ (ArcGIS, gis.kgp.kz): преступления по точке ---
KGP_QUERY_URL = "https://gis.kgp.kz/arcgis/rest/services/KPSSU/crime/FeatureServer/1/query"
CRIME_RADIUS_M = 1000


def _kgp_query(params, timeout=5):
    q = dict(params)
    q["f"] = "json"
    url = KGP_QUERY_URL + "?" + urllib.parse.urlencode(q)
    req = urllib.request.Request(url, headers={"User-Agent": "LANDVISION-prototype/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "error" in data:
        raise RuntimeError(str(data["error"]))
    return data


def _stat_value(data, name):
    attrs = data["features"][0]["attributes"]
    for k, v in attrs.items():
        if k.lower() == name.lower():
            return int(v)
    raise KeyError(name)


# Ошибки НЕ кэшируются (функции бросают исключение), кэшируются только успешные ответы.
@st.cache_data(ttl=86400, show_spinner=False)
def kgp_last_full_year():
    d = _kgp_query({
        "where": "1=1",
        "outStatistics": json.dumps([{"statisticType": "max", "onStatisticField": "yr",
                                      "outStatisticFieldName": "max_yr"}]),
    })
    max_yr = _stat_value(d, "max_yr")
    d2 = _kgp_query({
        "where": f"yr={max_yr}",
        "outStatistics": json.dumps([{"statisticType": "max", "onStatisticField": "period",
                                      "outStatisticFieldName": "max_p"}]),
    })
    max_p = _stat_value(d2, "max_p")
    return max_yr if max_p >= 12 else max_yr - 1


@st.cache_data(ttl=21600, show_spinner=False)
def kgp_count(lat, lon, year, radius):
    d = _kgp_query({
        "where": f"yr={int(year)}",
        "geometry": json.dumps({"x": lon, "y": lat, "spatialReference": {"wkid": 4326}}),
        "geometryType": "esriGeometryPoint",
        "inSR": 4326,
        "spatialRel": "esriSpatialRelIntersects",
        "distance": radius,
        "units": "esriSRUnit_Meter",
        "returnCountOnly": "true",
    })
    return int(d["count"])


@st.cache_data(ttl=21600, show_spinner=False)
def kgp_baseline(year, radius):
    counts = [kgp_count(la, lo, year, radius) for la, lo in COORDS_LIST]
    return sum(counts) / len(counts)


def fetch_crime_live(lat, lon):
    """Число зарегистрированных правонарушений в радиусе за последний полный год
    и относительный уровень (0/1/2). При недоступности сервиса возвращает None."""
    if time.time() < st.session_state.get("kgp_down_until", 0):
        return None
    try:
        year = kgp_last_full_year()
        count = kgp_count(round(lat, 4), round(lon, 4), year, CRIME_RADIUS_M)
        base = kgp_baseline(year, CRIME_RADIUS_M)
    except Exception:
        st.session_state["kgp_down_until"] = time.time() + 300  # не повторять 5 минут
        return None
    if base <= 0 and count <= 0:
        return None  # нет данных по этому району
    level, ratio = None, None
    if base > 0:
        ratio = count / base
        level = 0 if ratio < 0.75 else (1 if ratio <= 1.25 else 2)
    return {"count": count, "year": year, "ratio": ratio, "level": level, "radius": CRIME_RADIUS_M}


# Цепочка моделей Gemini: если первая недоступна (снята с поддержки), пробуем следующую.
# Свою модель можно задать в Secrets: GEMINI_MODEL = "..."
_models = [get_secret("GEMINI_MODEL", ""), "gemini-flash-latest", "gemini-2.5-flash", "gemini-3.5-flash"]
MODEL_CHAIN = []
for _m in _models:
    if _m and _m not in MODEL_CHAIN:
        MODEL_CHAIN.append(_m)

LANG_CODES = {"Русский": "ru-RU", "Қазақша": "kk-KZ", "English": "en-US"}


# --- Кадастровый номер ---
def normalize_cadastral(raw):
    """Возвращает (нормализованный_номер, статус): 'empty' | 'ok' | 'bad'.
    Формат: 4 группы цифр, например 20-313-029-142 (проверяется только формат)."""
    raw = (raw or "").strip()
    if not raw:
        return "", "empty"
    parts = [p for p in re.split(r"[\s\-./]+", raw) if p]
    if len(parts) == 4 and all(p.isdigit() for p in parts):
        a, b, c, d = parts
        if len(a) == 2 and len(b) in (2, 3) and len(c) == 3 and len(d) in (2, 3, 4):
            return f"{a}-{b}-{c}-{d}", "ok"
        return raw, "bad"
    if len(parts) == 1 and parts[0].isdigit() and len(parts[0]) in (11, 12):
        s = parts[0]
        return f"{s[:2]}-{s[2:5]}-{s[5:8]}-{s[8:]}", "ok"
    return raw, "bad"


# --- Работа с Gemini ---
class AIError(Exception):
    def __init__(self, kind, detail=""):
        super().__init__(detail)
        self.kind = kind
        self.detail = detail


def _classify(exc):
    s = str(exc).lower()
    if any(k in s for k in ("api key", "api_key", "permission_denied", "unauthenticated", "401", "403")):
        return "key"
    if any(k in s for k in ("429", "quota", "resource_exhausted", "rate limit")):
        return "quota"
    if any(k in s for k in ("404", "not found", "not_found", "no longer available", "deprecated")):
        return "model"
    if any(k in s for k in ("connection", "timeout", "timed out", "network", "unavailable", "503", "dns")):
        return "net"
    return "other"


def ai_error_msg(kind, t):
    return {
        "key": t["err_key"],
        "quota": t["err_quota"],
        "net": t["err_net"],
        "empty": t["err_empty"],
    }.get(kind, t["err_generic"])


def gemini_generate(api_key, contents, system_instruction=None):
    """Запрос к Gemini с запасными моделями. При ошибке бросает AIError (приложение не падает)."""
    try:
        client = genai.Client(api_key=api_key)
    except Exception as exc:
        raise AIError(_classify(exc), str(exc))
    last = AIError("other")
    for model in MODEL_CHAIN:
        try:
            cfg = types.GenerateContentConfig(system_instruction=system_instruction) if system_instruction else None
            resp = client.models.generate_content(model=model, contents=contents, config=cfg)
            text = (getattr(resp, "text", None) or "").strip()
            if not text:
                raise AIError("empty")
            return text
        except AIError:
            raise
        except Exception as exc:
            kind = _classify(exc)
            last = AIError(kind, str(exc))
            if kind in ("key", "quota", "net"):
                raise last
            continue  # модель недоступна или другая ошибка: пробуем следующую
    raise last


def history_to_contents(history):
    out = []
    for m in history[-20:]:
        role = "user" if m["role"] == "user" else "model"
        out.append(types.Content(role=role, parts=[types.Part(text=m["content"])]))
    return out


def transcribe_audio(api_key, audio_bytes, mime):
    contents = [types.Content(role="user", parts=[
        types.Part.from_bytes(data=audio_bytes, mime_type=mime or "audio/wav"),
        types.Part(text="Transcribe this speech exactly as spoken (it may be Russian, Kazakh or English). "
                        "Return only the transcription text, nothing else."),
    ])]
    return gemini_generate(api_key, contents)


def build_assistant_system(lang, ctx, report_text):
    report_part = (report_text or "No analysis has been run yet.")[:6000]
    return f"""You are the LANDVISION AI assistant, an expert in urban planning, construction and real estate
development in Kazakhstan (mainly Almaty).
Rules:
- Reply in the language the user writes in. If unclear, use {lang}.
- Be concise and practical (up to ~200 words unless asked for more). Use short lists when helpful.
- Use the plot context below. Do NOT invent official data (cadastral records, exact prices, crime statistics).
  If a number is a rough estimate, say so and suggest checking official sources (egov.kz, the local akimat, qamqor.gov.kz).
- This is not legal or financial advice; recommend a licensed specialist for final decisions.
- Stay on topic: land plots, zoning, construction, investment and the LANDVISION system.

Plot context:
- Location: {ctx['district']}
- Cadastral number: {ctx['cadastral'] or 'not provided'}
- Area: {ctx['area_sqm']} m2
- Zoning / purpose: {ctx['zoning']}
- Budget: {ctx['budget']} million KZT
- Surroundings: {ctx['neighbors']}
- Crime level (rough demo estimate, NOT official statistics): {ctx['crime']}

Latest analysis report:
{report_part}
"""


# --- Озвучка ответа (средствами браузера) ---
def detect_lang_code(text, default):
    if re.search(r"[әғқңөұүһіӘҒҚҢӨҰҮҺІ]", text):
        return "kk-KZ"
    if re.search(r"[а-яА-ЯёЁ]", text):
        return "ru-RU"
    if re.search(r"[a-zA-Z]", text):
        return "en-US"
    return default


TTS_TEMPLATE = """
<div style="display:flex;gap:8px;font-family:Arial,sans-serif;">
  <button id="sp" style="padding:8px 14px;border:none;border-radius:10px;background:#0F766E;color:#fff;font-weight:600;cursor:pointer;">__SPEAK__</button>
  <button id="st" style="padding:8px 14px;border:1px solid #0F766E;border-radius:10px;background:#fff;color:#0F766E;font-weight:600;cursor:pointer;">__STOP__</button>
</div>
<script>
  const text = __TEXT__;
  const code = "__LANG__";
  function pickVoice(prefix) {
    const vs = window.speechSynthesis.getVoices();
    return vs.find(v => v.lang.toLowerCase().startsWith(prefix)) || null;
  }
  document.getElementById("sp").onclick = function () {
    window.speechSynthesis.cancel();
    let prefix = code.slice(0, 2).toLowerCase();
    let voice = pickVoice(prefix);
    let lang = code;
    if (!voice && prefix === "kk") { lang = "ru-RU"; voice = pickVoice("ru"); }
    const u = new SpeechSynthesisUtterance(text);
    u.lang = lang;
    if (voice) u.voice = voice;
    window.speechSynthesis.speak(u);
  };
  document.getElementById("st").onclick = function () { window.speechSynthesis.cancel(); };
</script>
"""


def tts_buttons(text, default_code, t):
    clean = re.sub(r"[#*_`>|]", "", text)
    clean = re.sub(r"\s+", " ", clean).strip()[:3000]
    payload = json.dumps(clean, ensure_ascii=False).replace("</", "<\\/")
    code = detect_lang_code(clean, default_code)
    page = (TTS_TEMPLATE
            .replace("__SPEAK__", html_lib.escape(t["voice_speak"]))
            .replace("__STOP__", html_lib.escape(t["voice_stop"]))
            .replace("__TEXT__", payload)
            .replace("__LANG__", code))
    components.html(page, height=52)


# --- Боковая панель ---
secret_key = get_secret("GEMINI_API_KEY", "")

with st.sidebar:
    st.markdown(f'<div class="side-brand">{LOGO_IMG}<span>LANDVISION AI</span></div>', unsafe_allow_html=True)

    lang = st.selectbox("🌐 Language / Язык / Тіл", ["Русский", "Қазақша", "English"])
    t = TR[lang]

    st.caption(t["team_info"])
    st.divider()

    if secret_key:
        api_key = secret_key
        st.success(t["key_secret"])
    else:
        api_key = st.text_input(t["api_label"], type="password", help=t["api_help"])

    st.divider()
    st.markdown(t["kb_title"])
    st.markdown(t["kb_items"])

# --- Главный экран ---
st.markdown(
    f'<div class="hero"><div class="hero-title">{LOGO_IMG}<span>LANDVISION</span></div>'
    f'<div class="hero-sub">{t["subtitle"]}</div></div>',
    unsafe_allow_html=True
)

tab_analysis, tab_ai = st.tabs([t["tab_analysis"], t["tab_assistant"]])

with tab_analysis:
    # Шаг 1: Ввод параметров участка
    with st.container(border=True):
        st.subheader(t["sec1_title"])
        mode_idx = st.radio(t["loc_mode_label"], range(4), format_func=lambda i: t["loc_modes"][i],
                            horizontal=True, key="loc_mode")
        col1, col2, col3 = st.columns(3)
        coord_geo = None
        cadastral, cad_status = "", "empty"

        with col1:
            district_idx, base_district = 0, ""
            if mode_idx != 3:
                district_idx = st.selectbox(
                    t["district_label"],
                    range(len(t["districts"])),
                    format_func=lambda i: t["districts"][i]
                )
                base_district = t["districts"][district_idx]

            # ----- Свой адрес (поиск через OpenStreetMap) -----
            if mode_idx == 1:
                with st.form("addr_form", border=False):
                    addr_q = st.text_input(t["address_label"], placeholder=t["address_ph"])
                    addr_go = st.form_submit_button(t["address_btn"])
                if addr_go and addr_q.strip():
                    res, err = geocode_address(addr_q)
                    ss.pop("addr_pick", None)
                    ss["addr_results"], ss["addr_err"] = res, err
                    ss["geo_addr"] = res[0] if res else None
                if ss.get("addr_err"):
                    st.error(t["address_err"].format(err=ss["addr_err"]))
                elif ss.get("addr_results") is not None and not ss["addr_results"]:
                    st.warning(t["address_none"])
                elif ss.get("addr_results"):
                    results = ss["addr_results"]
                    if len(results) > 1:
                        pick = st.selectbox(t["address_pick"], range(len(results)),
                                            format_func=lambda i: results[i]["label"][:70], key="addr_pick")
                        ss["geo_addr"] = results[pick]
                    st.success(t["address_found"].format(label=ss["geo_addr"]["label"][:90]))
                else:
                    st.caption(t["address_wait"])

            # ----- Кадастровый номер (поиск в базе / API) -----
            elif mode_idx == 2:
                with st.form("cad_form", border=False):
                    cad_q = st.text_input(t["cadastral_label"], value="", placeholder=t["cadastral_ph"])
                    cad_go = st.form_submit_button(t["cad_btn"])
                if cad_go:
                    cn = norm_cn(cad_q)
                    if not cn:
                        ss["geo_cad"], ss["cad_msg"] = None, ("error", t["cad_bad"])
                    else:
                        entry, src, err = find_cadastral(cn)
                        if entry:
                            entry["cn"] = cn
                            ss["geo_cad"] = entry
                            src_name = t["cad_src_local"] if src == "local" else t["cad_src_api"]
                            ss["cad_msg"] = ("success", t["cad_found"].format(cn=cn, src=src_name))
                            # контур из базы -> сразу в карту и в площадь участка
                            if entry.get("poly"):
                                ss["plot_poly"], ss["poly_src"] = entry["poly"], "cad"
                                ss["map_ver"] += 1
                                sotka = poly_metrics(entry["poly"])[0] / 100
                            else:
                                sotka = entry.get("area_sotka")
                            if sotka:
                                ss["area_sotka"] = float(min(200.0, max(2.0, round(sotka, 1))))
                            ss["loc_key"] = f"{round(entry['lat'], 5)}_{round(entry['lon'], 5)}"
                        else:
                            ss["geo_cad"] = None
                            ss["cad_msg"] = ("warning", t["cad_api_err"].format(err=err) if err
                                             else t["cad_not_found"].format(cn=cn))
                if ss.get("cad_msg"):
                    getattr(st, ss["cad_msg"][0])(ss["cad_msg"][1])
                else:
                    st.caption(t["cad_wait"])
                if ss.get("geo_cad"):
                    cadastral, cad_status = ss["geo_cad"]["cn"], "ok"
                with st.expander(t["cad_db_title"]):
                    st.caption(t["cad_db_help"])
                    st.file_uploader(t["cad_upload"], type=["csv", "geojson", "json"], key="cad_file")
                    st.text_input(t["cad_endpoint"], key="cad_endpoint", placeholder="https://.../api?cn={cn}")
                    st.download_button(t["cad_template"],
                                       "cadastral,lat,lon,area_sotka,address\n20-313-029-142,43.2220,76.8512,12,example\n",
                                       file_name="cadastre_template.csv", mime="text/csv")

            # ----- Свои координаты -----
            elif mode_idx == 3:
                place_name = st.text_input(t["custom_address_label"], placeholder=t["custom_address_ph"])
                c_lat = st.number_input(t["lat_label"], min_value=-90.0, max_value=90.0,
                                        value=DEFAULT_LAT, step=0.001, format="%.5f")
                c_lon = st.number_input(t["lon_label"], min_value=-180.0, max_value=180.0,
                                        value=DEFAULT_LON, step=0.001, format="%.5f")
                coord_geo = {"lat": c_lat, "lon": c_lon,
                             "label": place_name.strip() or t["custom_loc_default"].format(lat=c_lat, lon=c_lon)}

            # Кадастровый номер как необязательное поле (для отчёта ИИ), когда это не режим поиска по кадастру
            if mode_idx != 2:
                cadastral_raw = st.text_input(t["cadastral_label"], value="", placeholder=t["cadastral_ph"],
                                              key="cad_optional")
                cadastral, cad_status = normalize_cadastral(cadastral_raw)
                if cad_status == "ok":
                    st.success(t["cad_ok"].format(num=cadastral))
                elif cad_status == "bad":
                    st.error(t["cad_bad"])

        with col2:
            area_sotka = st.number_input(t["area_label"], min_value=2.0, max_value=200.0, step=0.5, key="area_sotka")
            area_sqm = area_sotka * 100
            st.caption(f"{t['area_caption']}: **{area_sqm:,.0f} m²**")

            zoning_opts = list(t["zonings"]) + [t["other_opt"]]
            zoning = st.selectbox(t["zoning_label"], zoning_opts)
            if zoning == t["other_opt"]:
                zoning_custom = st.text_input(t["zoning_other_label"])
                zoning = zoning_custom.strip() or "not specified"

            crime_choice = st.selectbox(
                t["crime_label"], range(4),
                format_func=lambda i: t["crime_auto"] if i == 0 else t["crime_levels"][i - 1]
            )
            crime_slot = st.container()  # сюда ниже выводится подпись об источнике данных

        with col3:
            budget_mln = st.number_input(t["budget_label"], min_value=20, max_value=5000, value=250, step=10)
            neighbors = st.multiselect(
                t["neighbors_label"],
                t["neighbors_opts"],
                default=t["neighbors_def"]
            )
            neighbors_extra = st.text_input(t["neighbors_extra_label"])
            if neighbors_extra.strip():
                neighbors = list(neighbors) + [neighbors_extra.strip()]

        notes = st.text_area(t["notes_label"], placeholder=t["notes_ph"], height=80)

    # ----- Итоговая точка на карте -----
    geo = ss.get("geo_addr") if mode_idx == 1 else ss.get("geo_cad") if mode_idx == 2 else coord_geo
    if geo:
        lat, lon = geo["lat"], geo["lon"]
        location_label = geo.get("label") or geo.get("cn", "")
        district_name = location_label[:80] if mode_idx == 3 else f"{location_label[:80]} ({base_district})"
        exact = True
    else:
        lat, lon = COORDS_LIST[district_idx]
        location_label = base_district
        district_name = base_district
        exact = False

    # при смене точки старый нарисованный контур сбрасывается
    loc_key = f"{round(lat, 5)}_{round(lon, 5)}"
    if ss.get("loc_key") != loc_key:
        ss["loc_key"] = loc_key
        ss["plot_poly"], ss["poly_src"] = None, None
        ss["map_ver"] += 1

    # ----- Уровень преступности: данные КПСиСУ по точке (если выбрано «Авто»), иначе ручной выбор -----
    crime_live = None
    if crime_choice == 0:
        crime_live = fetch_crime_live(lat, lon)
    with crime_slot:
        if crime_live and crime_live["level"] is not None:
            crime_idx = crime_live["level"]
            crime_info = (f"{CRIME_EN[crime_idx]} (official KPSSU open data: {crime_live['count']} registered "
                          f"offenses within {crime_live['radius']} m in {crime_live['year']}; "
                          f"level is relative to the average of 5 reference points in Almaty)")
            crime_delta = f"{crime_live['count']} / {crime_live['radius']} m, {crime_live['year']}"
            st.caption(t["crime_live_note"].format(
                year=crime_live["year"], radius=crime_live["radius"], count=crime_live["count"]))
        else:
            if crime_choice == 0:
                crime_idx = CRIME_DEMO[district_idx] if mode_idx == 0 else None
                st.caption(t["crime_live_fail"])
            else:
                crime_idx = crime_choice - 1
            crime_info = ""
            crime_delta = "demo"
            st.caption(t["crime_demo_note"])

    if mode_idx in (1, 2) and not geo:
        st.caption(f"ℹ️ {t['loc_district_fallback']}")
    st.caption(t["map_caption"].format(lat=lat, lon=lon))

    tab_map, tab_3d = st.tabs([t["map_tab_plot"], t["map_tab_3d"]])


    def _apply_area(sotka):
        ss["area_sotka"] = float(min(200.0, max(2.0, round(sotka, 1))))


    def _clear_poly():
        ss["plot_poly"], ss["poly_src"] = None, None
        ss["map_ver"] += 1


    # ---------- Вкладка 1: 2D-карта + обводка участка ----------
    with tab_map:
        st.caption(t["draw_hint"])

        m = folium.Map(location=[lat, lon], zoom_start=17 if exact else 14, tiles=None, control_scale=True)
        folium.TileLayer("OpenStreetMap", name=t["map_base_osm"]).add_to(m)
        folium.TileLayer(
            tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            attr="Esri World Imagery", name=t["map_base_sat"],
        ).add_to(m)
        folium.Marker([lat, lon], tooltip=location_label[:80], icon=folium.Icon(color="red", icon="home")).add_to(m)
        # контур из кадастровой базы рисуем статично; нарисованный пользователем остаётся в слое Draw
        if ss["plot_poly"] and ss["poly_src"] == "cad":
            folium.Polygon(ss["plot_poly"], color="#16a34a", weight=3, fill=True, fill_opacity=0.25).add_to(m)
        Draw(
            export=False,
            draw_options={"polyline": False, "circle": False, "marker": False, "circlemarker": False,
                          "polygon": {"allowIntersection": False,
                                      "shapeOptions": {"color": "#16a34a", "weight": 3, "fillOpacity": 0.25}},
                          "rectangle": {"shapeOptions": {"color": "#16a34a", "weight": 3, "fillOpacity": 0.25}}},
            edit_options={"edit": False},
        ).add_to(m)
        folium.LayerControl(collapsed=True).add_to(m)

        out = st_folium(m, height=520, use_container_width=True, returned_objects=["all_drawings"],
                        key=f"plotmap_{ss['map_ver']}_{loc_key}")
        drawings = (out or {}).get("all_drawings") or []
        polys = [d for d in drawings if (d.get("geometry") or {}).get("type") == "Polygon"]
        if polys:
            ring = [[c[1], c[0]] for c in polys[-1]["geometry"]["coordinates"][0]]
            if ring != ss["plot_poly"]:
                ss["plot_poly"], ss["poly_src"] = ring, "draw"

        st.markdown(f"**{t['plot_title']}**")
        if ss["plot_poly"]:
            p_area, p_perim = poly_metrics(ss["plot_poly"])
            c1, c2, c3 = st.columns(3)
            c1.metric(t["plot_area"], f"{p_area:,.0f} m²")
            c2.metric(t["plot_area"], f"{p_area / 100:,.1f} {t['plot_area_unit']}")
            c3.metric(t["plot_perim"], f"{p_perim:,.0f} m")
            b1, b2 = st.columns(2)
            b1.button(t["plot_use"], on_click=_apply_area, args=(p_area / 100,), **stretch(st.button))
            b2.button(t["plot_clear"], on_click=_clear_poly, **stretch(st.button))
        else:
            st.info(t["plot_none"])

    # ---------- Вкладка 2: 3D-карта рисков ----------
    with tab_3d:
        st.warning(t["risk_demo_warn"])

        cA, cB = st.columns([3, 2])
        with cA:
            layer_idx = st.radio(t["risk_layers_label"], range(3), format_func=lambda i: t["risk_layers"][i],
                                 horizontal=True, key="risk_layer")
        with cB:
            only_high = st.checkbox(t["risk_only_high"], key="risk_only_high")
        threshold = 7.0 if only_high else 0.0

        crime_df, seis_df = demo_crime(), demo_seismic()
        with st.expander(t["risk_upload_title"]):
            up_c = st.file_uploader(t["risk_upload_crime"], type=["csv"], key="up_crime")
            up_s = st.file_uploader(t["risk_upload_seis"], type=["csv"], key="up_seis")
            try:
                if up_c is not None:
                    crime_df = read_points(up_c)
                if up_s is not None:
                    seis_df = read_points(up_s)
            except Exception as e:
                st.error(t["risk_data_err"].format(err=e))

        show_crime, show_seis = layer_idx in (0, 1), layer_idx in (0, 2)
        layers = []

        if show_seis:
            sd = seis_df[seis_df["score"] >= threshold].copy()
            sd["polygon"] = sd.apply(lambda r: [
                [r.lon - CELL_DLON / 2, r.lat - CELL_DLAT / 2], [r.lon + CELL_DLON / 2, r.lat - CELL_DLAT / 2],
                [r.lon + CELL_DLON / 2, r.lat + CELL_DLAT / 2], [r.lon - CELL_DLON / 2, r.lat + CELL_DLAT / 2]], axis=1)
            sd["color"] = sd["score"].apply(lambda s: lerp_color(SEIS_C0, SEIS_C1, (s - 1) / 9, 190))
            sd["elev"] = sd["score"] * 70
            sd["kind"] = t["risk_kind_seis"]
            sd["score_txt"] = sd["score"].round(1).astype(str) + " / 10"
            sd["name"] = sd["name"].astype(str)
            layers.append(pdk.Layer(
                "PolygonLayer", sd[["polygon", "color", "elev", "kind", "score_txt", "name"]],
                get_polygon="polygon", get_fill_color="color", get_elevation="elev",
                extruded=True, wireframe=False, pickable=True, auto_highlight=True, opacity=0.6))
            fault = pd.DataFrame([{"path": [[lo, la] for la, lo in FAULT_PATH], "kind": t["risk_legend_fault"],
                                   "score_txt": "", "name": t["risk_fault_name"]}])
            layers.append(pdk.Layer("PathLayer", fault, get_path="path", get_color=[88, 28, 135],
                                    get_width=80, width_min_pixels=3, pickable=True))

        if show_crime:
            cd = crime_df[crime_df["score"] >= threshold].copy()
            cd["color"] = cd["score"].apply(lambda s: lerp_color(CRIME_C0, CRIME_C1, (s - 1) / 9, 235))
            cd["elev"] = cd["score"] * 260
            cd["radius"] = 500 + cd["score"] * 60
            cd["kind"] = t["risk_kind_crime"]
            cd["score_txt"] = cd["score"].round(1).astype(str) + " / 10"
            cd["name"] = cd["name"].astype(str)
            cols = ["lat", "lon", "color", "elev", "radius", "kind", "score_txt", "name"]
            layers.append(pdk.Layer(  # область влияния очага (красное пятно)
                "ScatterplotLayer", cd[cols], get_position="[lon, lat]", get_radius="radius",
                get_fill_color=[239, 68, 68, 55], get_line_color=[185, 28, 28, 200],
                stroked=True, line_width_min_pixels=1, pickable=False))
            layers.append(pdk.Layer(  # столб — высота = уровень риска
                "ColumnLayer", cd[cols], get_position="[lon, lat]", get_elevation="elev", radius=260,
                get_fill_color="color", extruded=True, pickable=True, auto_highlight=True))

        # выбранный участок (зелёный)
        plot_df = pd.DataFrame([{"lat": lat, "lon": lon, "kind": t["risk_kind_plot"], "score_txt": "",
                                 "name": location_label[:60]}])
        layers.append(pdk.Layer("ScatterplotLayer", plot_df, get_position="[lon, lat]", get_radius=170,
                                get_fill_color=[22, 163, 74, 255], get_line_color=[255, 255, 255, 255],
                                stroked=True, line_width_min_pixels=2, pickable=True))
        if ss["plot_poly"]:
            pp = pd.DataFrame([{"polygon": [[lo, la] for la, lo in ss["plot_poly"]], "kind": t["risk_kind_plot"],
                                "score_txt": "", "name": location_label[:60]}])
            layers.append(pdk.Layer("PolygonLayer", pp, get_polygon="polygon", get_fill_color=[22, 163, 74, 210],
                                    get_elevation=120, extruded=True, pickable=True))

        deck = pdk.Deck(
            layers=layers,
            initial_view_state=pdk.ViewState(latitude=lat, longitude=lon, zoom=11.2, pitch=58, bearing=20),
            map_style="light",
            tooltip={"html": "<b>{name}</b><br/>{kind}: {score_txt}",
                     "style": {"backgroundColor": "#111827", "color": "white"}},
        )
        st.pydeck_chart(deck, height=600, **stretch(st.pydeck_chart))
        st.caption(t["risk_tip"])

        st.markdown(f"""
    <div style="display:flex;flex-wrap:wrap;gap:18px;font-size:0.9rem;margin:4px 0 12px 0">
      <span><span style="display:inline-block;width:46px;height:12px;border-radius:3px;margin-right:6px;
       background:linear-gradient(90deg,rgb(253,186,116),rgb(185,28,28))"></span>{t['risk_legend_crime']}</span>
      <span><span style="display:inline-block;width:46px;height:12px;border-radius:3px;margin-right:6px;
       background:linear-gradient(90deg,rgb(221,214,254),rgb(88,28,135))"></span>{t['risk_legend_seis']}</span>
      <span><span style="display:inline-block;width:46px;height:4px;background:#581c87;margin-right:6px;
       vertical-align:middle"></span>{t['risk_legend_fault']}</span>
      <span><span style="display:inline-block;width:12px;height:12px;border-radius:50%;background:#16a34a;
       margin-right:6px"></span>{t['risk_legend_plot']}</span>
    </div>""", unsafe_allow_html=True)

        st.markdown(f"**{t['risk_at_plot']}**")
        r1, r2 = st.columns(2)
        r1.metric(t["risk_m_seis"], f"{nearest_score(seis_df, lat, lon):.1f} {t['risk_scale']}")
        r2.metric(t["risk_m_crime"], f"{crime_at(crime_df, lat, lon):.1f} {t['risk_scale']}")


# --- Функция генерации анализа ---
def get_ai_analysis(district_name, area_sqm, zoning, budget_mln, neighbors, lang, api_key,
                    cadastral="", crime_idx=None, notes="", crime_info=""):
    crime_en = crime_info or (CRIME_EN[crime_idx] if crime_idx is not None else "unknown")
    prompt = f"""
    You are a professional AI architect and real estate development analyst for the LANDVISION system in Kazakhstan (Almaty).
    Analyze the following land plot:
    - Location: {district_name}
    - Cadastral number: {cadastral or 'not provided'}
    - Plot Area: {area_sqm} m² ({area_sqm/100} sotka)
    - Zoning / Purpose: {zoning}
    - Developer Budget: {budget_mln} million KZT
    - Surroundings (within 500m): {', '.join(neighbors) or 'not specified'}
    - Crime level in the area: {crime_en} (if no official source is named here, it is a rough demo/user estimate, NOT official statistics)
    - Extra wishes from the user: {notes.strip() or 'none'}
    
    CRITICAL: Write the entire response strictly in {lang}.
    
    Provide 4 structured sections:
    1. Urban Planning & Building Restrictions (SNiP RK & Almaty Master Plan): red lines, max building coverage ratio (BCR ~55-60%), boundary setbacks (min 3-6 m), parking requirements (1 space per 50 m²), and 9-point seismic zone requirements.
    2. Local Demand & Competition Analysis: evaluate market saturation and demand for pharmacies, minimarkets, offices, and cafes. Mention how the crime level affects security measures (lighting, CCTV, guards) and insurance.
    3. 3 Development Options (from compact to maximum):
       - Option A (Quick Start / Street Retail: Pharmacy + Minimarket)
       - Option B (Optimal: 2-story Commercial Center / Retail + Offices)
       - Option C (Maximum Zoning Potential: 3-story Mixed-Use Complex)
       For each option, specify Gross Building Area (GBA in m²), estimated construction cost (in million KZT), and payback period (years).
    4. Final AI Recommendation: which option best fits the {budget_mln} million KZT budget and why.
    """

    st.session_state["ai_warning"] = ""
    if api_key:
        try:
            return gemini_generate(api_key, prompt), prompt
        except AIError as e:
            st.session_state["ai_warning"] = f"{TR[lang]['api_warn']} {ai_error_msg(e.kind, TR[lang])}"
    else:
        st.session_state["ai_warning"] = TR[lang]["api_warn"]

    # Резервный расчёт на 3 языках
    gba_a = int(area_sqm * 0.45)
    gba_b = int(area_sqm * 0.55 * 2)
    gba_c = int(area_sqm * 0.60 * 3)
    cost_a = int(gba_a * 0.28)
    cost_b = int(gba_b * 0.34)
    cost_c = int(gba_c * 0.38)
    
    if lang == "Қазақша":
        fallback_text = f"""
### 1. Құрылыс шектеулері мен нормалар (ҚР ҚНжЕ / Алматы БЖЖ)
* **Құрылыс тығыздығы коэффициенті (КЗ):** учаскенің 55–60%-ынан аспауы тиіс (шамамен **{int(area_sqm*0.58)} м²** құрылыс ізі).
* **Шегіністер (Отступы):** қызыл сызықтан кемінде 6 м, көрші учаске шекарасынан 3 м (өрт қауіпсіздігі бойынша 6 м).
* **Сейсмикалық талап:** Алматы қаласы үшін **9 балл** — темірбетонды қаңқа (каркас) және күшейтілген іргетас міндетті.
* **Автотұрақ:** әрбір 50 м² коммерциялық алаңға кемінде 1 көлік орны қарастырылуы қажет.

### 2. Аудандағы сұраныс пен бәсекелестік талдауы ({district_name})
* **Дәріханалар (Аптеки):** Орташа бәсекелестік, бірақ тәулік бойы жұмыс істейтін форматқа сұраныс жоғары (**84/100 балл**).
* **Шағын маркет (Минимаркет):** Тұрғын үй массиві тығыз болғандықтан, «үй жанындағы дүкен» форматы өте тиімді (**91/100 балл**).
* **Кеңселер (Офисы B-класса):** Шағын бизнес пен білім беру орталықтары үшін тапшылық байқалады (**78/100 балл**).

### 3. Ұсынылатын құрылыс нұсқалары
1. **А нұсқасы (Стрит-ритейл: Дәріхана + Шағын маркет, 1 қабат):**
   * Жалпы ауданы (GBA): **{gba_a} м²**
   * Құрылыстың шамамен құны: **{cost_a} млн ₸**
   * Өтелу мерзімі: **3.2 жыл**
2. **Б нұсқасы (Коммерциялық орталық: Маркет + Дәріхана + 2-қабатта кеңселер):**
   * Жалпы ауданы (GBA): **{gba_b} м²**
   * Құрылыстың шамамен құны: **{cost_b} млн ₸**
   * Өтелу мерзімі: **4.1 жыл**
3. **В нұсқасы (3 қабатты әкімшілік-сауда кешені):**
   * Жалпы ауданы (GBA): **{gba_c} м²**
   * Құрылыстың шамамен құны: **{cost_c} млн ₸**
   * Өтелу мерзімі: **5.3 жыл**

### 4. ЖИ қорытынды ұсынысы
Сіздің **{budget_mln} млн ₸** бюджетіңізге ең оңтайлы шешім — **{'Б нұсқасы' if budget_mln >= cost_b else 'А нұсқасы'}**. Бұл нұсқа қызыл сызық пен автотұрақ талаптарын толық сақтай отырып, аудандағы сұранысы жоғары дәріхана мен шағын маркетті бір ғимаратта біріктіруге мүмкіндік береді.
        """
    elif lang == "English":
        fallback_text = f"""
### 1. Urban Planning & Building Restrictions (SNiP RK / Almaty Master Plan)
* **Building Coverage Ratio (BCR):** maximum 55–60% of the plot area (footprint up to **{int(area_sqm*0.58)} m²**).
* **Setbacks & Red Lines:** minimum 6 m setback from the street red line and 3–6 m from adjacent property boundaries per fire safety codes.
* **Seismic Requirements:** Almaty is a **9-point seismic zone** — a reinforced concrete frame with shear walls is mandatory.
* **Parking:** at least 1 parking space per 50 m² of commercial floor area must be allocated on-site.

### 2. Local Demand & Competition Analysis ({district_name})
* **Pharmacy (24/7):** High pedestrian traffic, demand index **84/100**. Corner entrance facing the main street is recommended.
* **Neighborhood Minimarket:** Shortage of modern convenience stores within walking distance, demand index **91/100**.
* **Offices / Education Center:** Moderate competition; 40–80 m² flexible units are in high demand, index **78/100**.

### 3. Development Options
1. **Option A — Street Retail (1 floor: Pharmacy + Minimarket):**
   * Gross Building Area (GBA): **{gba_a} m²**
   * Estimated Construction Cost: **{cost_a} mln ₸**
   * Payback Period: **3.2 years**
2. **Option B — Commercial Center (2 floors: Retail on 1st + Offices on 2nd):**
   * Gross Building Area (GBA): **{gba_b} m²**
   * Estimated Construction Cost: **{cost_b} mln ₸**
   * Payback Period: **4.1 years**
3. **Option C — Mixed-Use Complex (3 floors, max zoning potential):**
   * Gross Building Area (GBA): **{gba_c} m²**
   * Estimated Construction Cost: **{cost_c} mln ₸**
   * Payback Period: **5.3 years**

### 4. Final AI Recommendation
Given your stated budget of **{budget_mln} mln ₸**, the optimal choice is **{'Option B' if budget_mln >= cost_b else 'Option A'}**. It fully complies with parking and setback rules on a {area_sqm:,.0f} m² plot while capturing the highest-demand retail niches (minimarket + pharmacy).
        """
    else:
        fallback_text = f"""
### 1. Градостроительные ограничения (СНиП РК и ПДП г. Алматы)
* **Коэффициент застройки (КЗ):** не более 55–60% от площади участка (пятно застройки до **{int(area_sqm*0.58)} м²**).
* **Отступы и красные линии:** минимум 6 м от красной линии улицы и 3–6 м от смежных границ по противопожарным нормам.
* **Сейсмичность:** площадка расположена в зоне **9 баллов** (обязателен монолитный ж/б каркас с диафрагмами жёсткости).
* **Парковочные места:** не менее 1 машино-места на каждые 50 м² коммерческой площади (необходимо выделить зону на участке).

### 2. Анализ спроса и конкуренции ({district_name})
* **Аптека (24/7):** Высокий пешеходный трафик, индекс спроса **84/100**. Рекомендуется угловой вход с первой линии.
* **Минимаркет у дома:** Дефицит современных форматов в шаговой доступности, индекс спроса **91/100**.
* **Офисы / Учебный центр:** Умеренная конкуренция, востребованы блоки по 40–80 м², индекс спроса **78/100**.

### 3. Варианты застройки участка
1. **Вариант А — Стрит-ритейл (1 этаж: Аптека + Минимаркет):**
   * Общая площадь (GBA): **{gba_a} м²**
   * Ориентировочная стоимость строительства: **{cost_a} млн ₸**
   * Срок окупаемости: **3.2 года**
2. **Вариант Б — Коммерческий центр (2 этажа: Ритейл на 1-м + Офисы на 2-м):**
   * Общая площадь (GBA): **{gba_b} м²**
   * Ориентировочная стоимость строительства: **{cost_b} млн ₸**
   * Срок окупаемости: **4.1 года**
3. **Вариант В — Многофункциональный комплекс (3 этажа, макс. потенциал ПДП):**
   * Общая площадь (GBA): **{gba_c} м²**
   * Ориентировочная стоимость строительства: **{cost_c} млн ₸**
   * Срок окупаемости: **5.3 года**

### 4. Итоговая рекомендация ИИ
Под заявленный бюджет **{budget_mln} млн ₸** оптимальным является **{'Вариант Б' if budget_mln >= cost_b else 'Вариант А'}**. Он укладывается в нормы по парковке и отступам на участке {area_sqm:,.0f} м² и закрывает главный дефицит локации (минимаркет + аптека).
        """
    return fallback_text, prompt


# --- Вывод результатов анализа ---
def render_results(res, t):
    area_sqm = res["area_sqm"]

    if res.get("warning"):
        st.info(res["warning"])
    st.success(t["success"])

    # Визуальные метрики
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric(t["m1"], f"{int(area_sqm*0.58)} m²", "BCR / КЗ = 0.58")
    m2.metric(t["m2"], "91 / 100", t["m2_delta"])
    m3.metric(t["m3"], "84 / 100", t["m3_delta"])
    m4.metric(t["m4"], "78 / 100", t["m4_delta"])
    crime_idx = res.get("crime_idx")
    crime_label = t["crime_unknown"] if crime_idx is None else t["crime_levels"][crime_idx]
    m5.metric(t["crime_metric"], crime_label, res.get("crime_delta", "demo"), delta_color="off")
    st.caption(t["crime_demo_note"])

    # График сравнения вариантов
    gba_a, gba_b, gba_c = int(area_sqm * 0.45), int(area_sqm * 1.1), int(area_sqm * 1.8)
    chart_df = pd.DataFrame({
        t["chart_x"]: t["chart_bars"],
        t["chart_cost"]: [int(gba_a * 0.28), int(gba_b * 0.34), int(gba_c * 0.38)],
        t["chart_rev"]: [int(gba_a * 0.44), int(gba_b * 0.42), int(gba_c * 0.36)]
    })
    fig = px.bar(
        chart_df,
        x=t["chart_x"],
        y=[t["chart_cost"], t["chart_rev"]],
        barmode="group",
        title=t["chart_title"],
        color_discrete_sequence=["#0F766E", "#F59E0B"]
    )
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        legend_title_text="", yaxis_title="", margin=dict(t=60, l=10, r=10, b=10)
    )
    st.plotly_chart(fig, **stretch(st.plotly_chart))

    # Текстовый отчёт ИИ
    with st.container(border=True):
        st.markdown(res["report_text"])

    with st.expander(t["expander"]):
        st.code(res["prompt"], language="text")


# --- Кнопка запуска и результаты (хранятся в session_state, не пропадают при работе с ассистентом) ---
with tab_analysis:
    if st.button(t["btn_run"], type="primary", **stretch(st.button)):
        with st.spinner(t["spinner"]):
            report_text, used_prompt = get_ai_analysis(
                district_name, area_sqm, zoning, budget_mln, neighbors, lang, api_key,
                cadastral=cadastral if cad_status == "ok" else "",
                crime_idx=crime_idx,
                notes=notes,
                crime_info=crime_info,
            )
        st.session_state["analysis"] = {
            "report_text": report_text,
            "prompt": used_prompt,
            "area_sqm": area_sqm,
            "crime_idx": crime_idx,
            "crime_delta": crime_delta,
            "warning": st.session_state.get("ai_warning", ""),
        }

    analysis = st.session_state.get("analysis")
    if analysis:
        render_results(analysis, t)
    else:
        st.info(t["result_hint"])


# --- ИИ-ассистент (текст + голос) ---
def _rerun():
    fn = getattr(st, "rerun", None) or getattr(st, "experimental_rerun")
    fn()


if "chat" not in st.session_state:
    st.session_state["chat"] = []
if "audio_key" not in st.session_state:
    st.session_state["audio_key"] = 0

assistant_ctx = {
    "district": district_name,
    "cadastral": cadastral if cad_status == "ok" else "",
    "area_sqm": f"{area_sqm:,.0f}",
    "zoning": zoning,
    "budget": budget_mln,
    "neighbors": ", ".join(neighbors) or "not specified",
    "crime": crime_info or (CRIME_EN[crime_idx] if crime_idx is not None else "unknown"),
}

with tab_ai:
    st.subheader(t["assistant_title"])
    st.caption(t["assistant_intro"])
    if not api_key:
        st.info(t["assistant_no_key"])

    pending = None

    # Голосовой ввод: запись -> распознавание через Gemini -> вопрос ассистенту
    with st.expander(t["voice_title"]):
        if hasattr(st, "audio_input"):
            st.caption(t["voice_hint"])
            audio = st.audio_input(
                t["voice_title"],
                key=f"audio_{st.session_state['audio_key']}",
                label_visibility="collapsed",
            )
            if audio is not None and api_key:
                audio_bytes = audio.getvalue()
                audio_hash = hashlib.md5(audio_bytes).hexdigest()
                if audio_hash != st.session_state.get("last_audio_hash"):
                    st.session_state["last_audio_hash"] = audio_hash
                    with st.spinner(t["voice_transcribing"]):
                        try:
                            pending = transcribe_audio(api_key, audio_bytes, getattr(audio, "type", None))
                        except AIError as e:
                            if e.kind in ("empty", "other", "model"):
                                st.error(t["voice_fail"])
                            else:
                                st.error(ai_error_msg(e.kind, t))
        else:
            st.warning(t["voice_unsupported"])

    # История чата
    for msg in st.session_state["chat"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Озвучка последнего ответа
    last_answer = next((m for m in reversed(st.session_state["chat"]) if m["role"] == "assistant"), None)
    if last_answer:
        tts_buttons(last_answer["content"], LANG_CODES[lang], t)
        st.caption(t["voice_tts_note"])

    typed = st.chat_input(t["assistant_ph"], disabled=not api_key)
    if typed:
        pending = typed

    if st.session_state["chat"]:
        if st.button(t["assistant_clear"], key="clear_chat"):
            st.session_state["chat"] = []
            _rerun()

    # Обработка нового вопроса
    if pending and api_key:
        st.session_state["chat"].append({"role": "user", "content": pending})
        with st.chat_message("user"):
            st.markdown(pending)
        answered = False
        with st.chat_message("assistant"):
            with st.spinner(t["assistant_thinking"]):
                try:
                    system_prompt = build_assistant_system(
                        lang, assistant_ctx,
                        (st.session_state.get("analysis") or {}).get("report_text", "")
                    )
                    answer = gemini_generate(
                        api_key, history_to_contents(st.session_state["chat"]), system_prompt
                    )
                    st.session_state["chat"].append({"role": "assistant", "content": answer})
                    st.session_state["audio_key"] += 1  # очистить виджет записи
                    answered = True
                except AIError as e:
                    st.session_state["chat"].pop()  # убрать вопрос без ответа
                    st.error(ai_error_msg(e.kind, t))
        if answered:
            _rerun()
