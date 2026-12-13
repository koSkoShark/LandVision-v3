import streamlit as st
import streamlit.components.v1 as components


THEMES = {
    "dark": {
        "bg": "#131314", "card": "#1E1F20", "chip": "#2A2A2D", "chip-hover": "#35363A",
        "line": "#323437", "text": "#E3E3E3", "text2": "#9AA0A6", "muted": "#8E918F",
        "chip-text": "#C4C7C5", "accent": "#A8C7FA", "accent-hover": "#BBD3FB",
        "on-accent": "#131314", "focus": "rgba(168,199,250,.45)", "focus-soft": "rgba(168,199,250,.15)",
        "glow-min": ".75", "glow-max": "1", "blend": "normal",
    },
    "light": {
        "bg": "#FFFFFF", "card": "#F0F4F9", "chip": "#E9EEF6", "chip-hover": "#DDE5F1",
        "line": "#D5DCE6", "text": "#1F1F1F", "text2": "#5F6368", "muted": "#80868B",
        "chip-text": "#444746", "accent": "#0B57D0", "accent-hover": "#0A4BB5",
        "on-accent": "#FFFFFF", "focus": "rgba(11,87,208,.45)", "focus-soft": "rgba(11,87,208,.12)",
        "glow-min": ".55", "glow-max": ".85", "blend": "normal",
    },
}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@500;600;700;800&family=Nunito:wght@400;500;600&display=swap');

:root {
/*VARS*/
}

/* ---------- Базовые настройки ---------- */
html, body, .stApp, [class*="css"] {
  font-family: 'Nunito', sans-serif !important;
  font-weight: 400;
  color: var(--lv-text);
}
.stApp { background: var(--lv-bg); }

/* Скрыть стандартные элементы Streamlit */
#MainMenu, footer, header[data-testid="stHeader"], [data-testid="stToolbar"],
[data-testid="stDecoration"], [data-testid="stStatusWidget"] {
  display: none !important;
  visibility: hidden !important;
}

/* Контент выше свечения + нижний отступ под него */
.block-container {
  position: relative;
  z-index: 1;
  max-width: 760px;
  padding: 1.5rem 1.25rem 11rem 1.25rem !important;
}

h1, h2, h3, h4 { font-family: 'Manrope', 'Nunito', sans-serif !important; font-weight: 600 !important; letter-spacing: -0.01em; color: var(--lv-text); }
p, label, span { font-weight: 400; }

/* ---------- Шапка ---------- */
.lv-header {
  display: flex; justify-content: space-between; align-items: center;
  padding: 4px 0 8px 0;
}
.lv-logo { display: flex; align-items: center; gap: 10px; font-family: 'Manrope', sans-serif; font-size: 16px; font-weight: 700; letter-spacing: .2px; }
.lv-logo svg { color: var(--lv-accent); }
.lv-avatar {
  width: 32px; height: 32px; border-radius: 50%; background: var(--lv-chip);
  display: flex; align-items: center; justify-content: center;
  font-size: 12px; color: var(--lv-chip-text);
}

/* ---------- Hero ---------- */
.lv-eyebrow { font-family: 'Nunito', sans-serif; font-size: 12px; font-weight: 400; letter-spacing: .04em; color: var(--lv-muted); margin: 28px 0 10px 0; }
h1.lv-title, .lv-title {
  font-family: 'Manrope', sans-serif !important;
  font-size: 36px; font-weight: 800 !important; line-height: 1.15;
  letter-spacing: -0.03em !important; margin: 0 0 14px 0; padding: 0; color: var(--lv-text);
}
.lv-grad {
  background: var(--lv-grad); background-size: 300% 100%;
  -webkit-background-clip: text; background-clip: text; color: transparent;
  animation: lvflow 9s ease-in-out infinite;
}
.lv-sub { font-family: 'Nunito', sans-serif; font-size: 14.5px; font-weight: 400; line-height: 1.65; color: var(--lv-text2); margin: 0 0 18px 0; max-width: 520px; }

/* ---------- Поле ввода-«пилюля» ---------- */
[data-testid="stTextInput"] div[data-baseweb="input"],
[data-testid="stTextInput"] div[data-baseweb="base-input"] {
  background: var(--lv-card) !important;
  border: none !important;
  border-radius: 28px !important;
}
[data-testid="stTextInput"] input {
  background: transparent !important;
  color: var(--lv-text) !important;
  padding: 14px 20px !important;
  font-size: 14px !important;
}
[data-testid="stTextInput"] input::placeholder { color: var(--lv-muted) !important; }
[data-testid="stTextInput"] div[data-baseweb="input"]:focus-within {
  box-shadow: 0 0 0 1px var(--lv-focus), 0 0 18px var(--lv-focus-soft) !important;
}

/* Остальные поля (selectbox, number, textarea) */
div[data-baseweb="select"] > div,
[data-testid="stNumberInput"] div[data-baseweb="input"],
[data-testid="stTextArea"] textarea {
  background: var(--lv-card) !important;
  border: none !important;
  border-radius: 12px !important;
  color: var(--lv-text) !important;
}

/* ---------- Кнопки ---------- */
.stButton > button,
button[data-testid="stBaseButton-secondary"] {
  background: var(--lv-chip) !important;
  color: var(--lv-chip-text) !important;
  border: none !important;
  border-radius: 16px !important;
  padding: 6px 16px !important;
  font-size: 13px !important;
  font-weight: 400 !important;
  box-shadow: none !important;
  transition: var(--lv-trans);
}
.stButton > button:hover { background: var(--lv-chip-hover) !important; color: var(--lv-text) !important; }

button[data-testid="stBaseButton-primary"] {
  background: var(--lv-accent) !important;
  color: var(--lv-on-accent) !important;
  border: none !important;
  border-radius: 28px !important;
  padding: 8px 22px !important;
  font-weight: 500 !important;
  box-shadow: none !important;
}
button[data-testid="stBaseButton-primary"]:hover { background: var(--lv-accent-hover) !important; }

/* ---------- Карточки и показатели ---------- */
.lv-card {
  background: var(--lv-card); border-radius: 16px; padding: 0;
  overflow: hidden; position: relative;
}
.lv-map-tag {
  position: absolute; left: 12px; bottom: 12px;
  background: var(--lv-chip); border-radius: 8px;
  padding: 6px 10px; font-size: 12px; color: var(--lv-text);
}

[data-testid="stMetric"] {
  background: var(--lv-card);
  border-radius: 12px;
  padding: 14px 16px !important;
}
[data-testid="stMetricLabel"] p { font-family: 'Nunito', sans-serif !important; font-size: 12px !important; font-weight: 400 !important; color: var(--lv-muted) !important; }
[data-testid="stMetricValue"] { font-family: 'Manrope', sans-serif !important; font-size: 22px !important; font-weight: 600 !important; color: var(--lv-text); }

/* Вкладки, экспандеры, таблицы */
[data-baseweb="tab-list"] { gap: 6px; background: transparent; }
[data-baseweb="tab"] { background: var(--lv-chip) !important; border-radius: 16px !important; color: var(--lv-chip-text) !important; padding: 6px 16px !important; }
[data-baseweb="tab"][aria-selected="true"] { background: var(--lv-accent) !important; color: var(--lv-on-accent) !important; }
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] { display: none !important; }
[data-testid="stExpander"] { background: var(--lv-card); border: none !important; border-radius: 12px; }
[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }
hr { border-color: var(--lv-line) !important; }

/* ---------- Переливающийся низ ---------- */
.lv-bottom {
  position: fixed; left: 0; right: 0; bottom: 0;
  height: 150px; pointer-events: none; z-index: 0; overflow: hidden;
}
.lv-glow {
  position: absolute; left: -10%; right: -10%; bottom: -70px; height: 170px;
  background: var(--lv-grad); background-size: 300% 100%;
  filter: blur(46px);
  transform-origin: bottom;
  animation: lvflow 9s ease-in-out infinite, lvpulse 5s ease-in-out infinite;
  mix-blend-mode: var(--lv-blend);
}
.lv-line {
  position: absolute; left: 0; right: 0; bottom: 0; height: 3px;
  background: var(--lv-grad); background-size: 300% 100%;
  animation: lvflow 9s ease-in-out infinite;
}

@keyframes lvflow {
  0%   { background-position: 0% 50%; }
  50%  { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}
@keyframes lvpulse {
  0%, 100% { opacity: var(--lv-glow-min); transform: scaleY(1); }
  50%      { opacity: var(--lv-glow-max); transform: scaleY(1.15); }
}

/* ---------- Карта ---------- */
.stApp iframe { border: none; border-radius: 16px; }
.lv-c { fill: none; stroke: var(--lv-line); }
.lv-poly { fill: var(--lv-accent); fill-opacity: .15; stroke: var(--lv-accent); stroke-width: 1.2; }
.lv-dot { fill: var(--lv-accent); }

/* ---------- Анимации ---------- */
:root {
  --lv-ease: cubic-bezier(.22, .61, .36, 1);
  --lv-trans: background-color .4s var(--lv-ease), color .4s var(--lv-ease), border-color .4s var(--lv-ease),
              box-shadow .4s var(--lv-ease), transform .3s var(--lv-ease), opacity .3s var(--lv-ease);
}
html { scroll-behavior: smooth; }

/* Плавная смена темы: цвета перетекают, а не щёлкают */
:where(.stApp, .stApp *):not(.lv-glow):not(.lv-line) { transition: var(--lv-trans); }

@keyframes lvfadeup { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
@keyframes lvfade   { from { opacity: 0; } to { opacity: 1; } }
@keyframes lvpop    { from { opacity: 0; transform: scale(.97); } to { opacity: 1; transform: none; } }

/* Появление блоков страницы по очереди */
.block-container > [data-testid="stVerticalBlock"] > *:not(:has(.lv-bottom)) {
  animation: lvfadeup .6s var(--lv-ease) backwards;
}
.block-container > [data-testid="stVerticalBlock"] > *:nth-child(2) { animation-delay: .04s; }
.block-container > [data-testid="stVerticalBlock"] > *:nth-child(3) { animation-delay: .08s; }
.block-container > [data-testid="stVerticalBlock"] > *:nth-child(4) { animation-delay: .12s; }
.block-container > [data-testid="stVerticalBlock"] > *:nth-child(5) { animation-delay: .16s; }
.block-container > [data-testid="stVerticalBlock"] > *:nth-child(6) { animation-delay: .20s; }
.block-container > [data-testid="stVerticalBlock"] > *:nth-child(7) { animation-delay: .24s; }
.block-container > [data-testid="stVerticalBlock"] > *:nth-child(n+8) { animation-delay: .28s; }

/* Нажатия и наведение */
.stButton > button:hover { transform: translateY(-1px); }
.stButton > button:active { transform: scale(.96); transition-duration: .1s; }
[data-testid="stMetric"]:hover, .lv-card:hover { transform: translateY(-2px); }

/* Вкладки: контент плавно появляется, ряд вкладок плавно скроллится */
[data-baseweb="tab-panel"] { animation: lvfadeup .45s var(--lv-ease); }
[data-baseweb="tab-list"] {
  overflow-x: auto; scroll-behavior: smooth; scrollbar-width: none; -webkit-overflow-scrolling: touch;
}
[data-baseweb="tab-list"]::-webkit-scrollbar { display: none; }

/* Уведомления, выпадающие списки, раскрытие блоков, графики и таблицы */
[data-testid="stAlert"], [data-testid="stToast"], [data-baseweb="popover"] { animation: lvpop .35s var(--lv-ease); }
[data-testid="stExpander"] details[open] > div:last-child { animation: lvfade .35s var(--lv-ease); }
[data-testid="stDataFrame"], [data-testid="stPlotlyChart"], [data-testid="stImage"],
[data-testid="stVegaLiteChart"], [data-testid="stArrowVegaLiteChart"] { animation: lvfade .6s var(--lv-ease); }

/* Невидимый компонент для свайпа не занимает места */
[data-testid="stElementContainer"]:has(iframe[height="0"]) { position: absolute; width: 0; height: 0; overflow: hidden; }

/* Если у человека включено «уменьшить движение», анимации отключаются */
@media (prefers-reduced-motion: reduce) {
  .stApp *, .stApp *::before, .stApp *::after {
    animation-duration: .001ms !important; animation-iteration-count: 1 !important;
    transition-duration: .001ms !important; scroll-behavior: auto !important;
  }
}

/* ---------- Кнопка смены темы ---------- */
[data-testid="stHorizontalBlock"]:has(.st-key-lv_theme_toggle) {
  flex-wrap: nowrap !important; align-items: center !important; gap: 0 !important;
}
[data-testid="stHorizontalBlock"]:has(.st-key-lv_theme_toggle) > :is([data-testid="stColumn"], [data-testid="column"]) {
  min-width: 0 !important; width: auto !important;
}
[data-testid="stHorizontalBlock"]:has(.st-key-lv_theme_toggle) > :is([data-testid="stColumn"], [data-testid="column"]):first-child { flex: 1 1 auto !important; }
[data-testid="stHorizontalBlock"]:has(.st-key-lv_theme_toggle) > :is([data-testid="stColumn"], [data-testid="column"]):last-child { flex: 0 0 auto !important; }
.st-key-lv_theme_toggle { display: flex; justify-content: flex-end; }
.st-key-lv_theme_toggle button {
  width: 36px !important; height: 36px !important; min-height: 36px !important;
  padding: 0 !important; border-radius: 50% !important;
  background: transparent !important; color: var(--lv-muted) !important;
  border: none !important; box-shadow: none !important;
  display: flex; align-items: center; justify-content: center;
  transition: var(--lv-trans);
}
.st-key-lv_theme_toggle button:hover { background: var(--lv-chip) !important; color: var(--lv-text) !important; transform: rotate(18deg); }
.st-key-lv_theme_toggle button:active { transform: scale(.88) !important; }
.st-key-lv_theme_toggle button [data-testid="stMarkdownContainer"] { display: none !important; }
.st-key-lv_theme_toggle button [data-testid="stIconMaterial"] { font-size: 20px !important; margin: 0 !important; }

/* ---------- Мобильная версия ---------- */
@media (max-width: 640px) {
  .block-container { padding: 1rem 1rem 10rem 1rem !important; }
  h1.lv-title, .lv-title { font-size: 30px; }
}
</style>
"""

EXTRA_CSS = """
<style>
/* ===== Доп. оформление виджетов (чтобы обе темы выглядели цельно) ===== */
.stApp p, .stApp li, .stApp label, .stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stWidgetLabel"] p, .stApp [data-testid="stRadio"] label p,
.stApp [data-testid="stCheckbox"] label p { color: var(--lv-text); }
.stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] p { color: var(--lv-text2) !important; }
.stApp [data-testid="stMetricDelta"] { color: var(--lv-text2); }

/* Выпадающие списки и теги */
[data-baseweb="popover"] > div, [data-baseweb="popover"] ul, [data-baseweb="menu"] {
  background: var(--lv-card) !important; color: var(--lv-text) !important; border-radius: 12px !important;
}
[data-baseweb="menu"] li, [data-baseweb="popover"] li, [role="option"] { color: var(--lv-text) !important; background: transparent !important; }
[data-baseweb="menu"] li:hover, [role="option"]:hover, [role="option"][aria-selected="true"] { background: var(--lv-chip) !important; }
div[data-baseweb="select"] span, div[data-baseweb="select"] input, div[data-baseweb="select"] svg { color: var(--lv-text) !important; fill: var(--lv-text2) !important; }
span[data-baseweb="tag"] { background: var(--lv-chip) !important; color: var(--lv-chip-text) !important; border-radius: 12px !important; }
span[data-baseweb="tag"] * { color: var(--lv-chip-text) !important; }

/* Поля: числа, текст, пароль */
[data-testid="stNumberInput"] input, [data-testid="stTextArea"] textarea { color: var(--lv-text) !important; }
[data-testid="stNumberInput"] button { background: transparent !important; color: var(--lv-text2) !important; }
[data-testid="stTextArea"] textarea::placeholder, [data-testid="stNumberInput"] input::placeholder { color: var(--lv-muted) !important; }

/* Уведомления (плоский стиль, без рамок) */
[data-testid="stAlert"], [data-testid="stAlertContainer"] {
  background: var(--lv-card) !important; border: none !important; border-radius: 12px !important;
}
[data-testid="stAlert"] *, [data-testid="stAlertContainer"] * { color: var(--lv-text) !important; }

/* Контейнеры, формы, раскрывающиеся блоки */
[data-testid="stVerticalBlockBorderWrapper"] { border-color: var(--lv-line) !important; border-radius: 16px !important; }
[data-testid="stForm"] { border: none !important; padding: 0 !important; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * { color: var(--lv-text) !important; }
[data-testid="stExpander"] details { border: none !important; }

/* Кнопки в формах, загрузка и скачивание файлов */
[data-testid="stFormSubmitButton"] button, [data-testid="stDownloadButton"] button,
[data-testid="stFileUploader"] button, button[data-testid^="stBaseButton-secondaryFormSubmit"] {
  background: var(--lv-chip) !important; color: var(--lv-chip-text) !important; border: none !important;
  border-radius: 16px !important; padding: 6px 16px !important; font-size: 13px !important; box-shadow: none !important;
}
[data-testid="stFormSubmitButton"] button:hover, [data-testid="stDownloadButton"] button:hover,
[data-testid="stFileUploader"] button:hover { background: var(--lv-chip-hover) !important; color: var(--lv-text) !important; }
[data-testid="stFileUploaderDropzone"] { background: var(--lv-card) !important; border: none !important; border-radius: 12px !important; }
[data-testid="stFileUploaderDropzone"] * { color: var(--lv-text2) !important; }

/* Переключатель языка (segmented control) */
button[data-testid^="stBaseButton-segmented_control"] {
  background: var(--lv-chip) !important; color: var(--lv-chip-text) !important; border: none !important;
  box-shadow: none !important; border-radius: 16px !important;
}
button[data-testid="stBaseButton-segmented_controlActive"] { background: var(--lv-accent) !important; color: var(--lv-on-accent) !important; }
[data-testid="stButtonGroup"] { gap: 6px; }

/* Код, чат, ввод чата */
[data-testid="stCode"], [data-testid="stCode"] pre, [data-testid="stCodeBlock"] pre { background: var(--lv-card) !important; border-radius: 12px !important; }
[data-testid="stCode"] code, [data-testid="stCodeBlock"] code { color: var(--lv-text) !important; }
[data-testid="stChatMessage"] { background: var(--lv-card) !important; border-radius: 16px !important; border: none !important; }
[data-testid="stChatInput"] > div, [data-testid="stChatInputTextArea"] { background: var(--lv-card) !important; border: none !important; border-radius: 28px !important; }
[data-testid="stChatInput"] textarea { color: var(--lv-text) !important; }

/* Карты: pydeck — тоже карточка со скруглением */
[data-testid="stDeckGlJsonChart"] { border-radius: 16px; overflow: hidden; }
/* ===== Поиск в шапке (пилюля со стрелкой, как в макете) ===== */
.st-key-hero_search [data-testid="stForm"] { position: relative; }
.st-key-hero_search [data-testid="stTextInput"] input { padding-right: 62px !important; padding-top: 16px !important; padding-bottom: 16px !important; }
.st-key-hero_search [data-testid="InputInstructions"] { display: none !important; }
.st-key-hero_search [data-testid="stFormSubmitButton"] {
  position: absolute; right: 9px; top: 50%; transform: translateY(-50%); width: auto !important; z-index: 2;
}
.st-key-hero_search [data-testid="stFormSubmitButton"] button {
  width: 38px !important; height: 38px !important; min-height: 38px !important; padding: 0 !important;
  border-radius: 50% !important; background: var(--lv-accent) !important; color: var(--lv-on-accent) !important;
  display: flex; align-items: center; justify-content: center;
}
.st-key-hero_search [data-testid="stFormSubmitButton"] button:hover { background: var(--lv-accent-hover) !important; transform: scale(1.06); }
.st-key-hero_search [data-testid="stFormSubmitButton"] button [data-testid="stMarkdownContainer"] { display: none !important; }
.st-key-hero_search [data-testid="stFormSubmitButton"] button [data-testid="stIconMaterial"] { font-size: 20px !important; margin: 0 !important; }

/* ===== Карточки-показатели: 4 в ряд на компьютере, 2×2 на телефоне ===== */
@media (max-width: 640px) {
  .st-key-kpis [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; gap: 10px !important; }
  .st-key-kpis [data-testid="stHorizontalBlock"] > :is([data-testid="stColumn"], [data-testid="column"]) {
    min-width: calc(50% - 6px) !important; flex: 1 1 calc(50% - 6px) !important; width: auto !important;
  }
}

/* ===== Компьютер: крупнее заголовок, шире описание ===== */
@media (min-width: 900px) {
  h1.lv-title, .lv-title { font-size: 48px; }
  .lv-sub { font-size: 16px; max-width: 640px; }
  .lv-eyebrow { margin-top: 36px; }
}
</style>
"""

PHONE_CSS = """
<style>
/* ===== Режим «Телефон»: узкая колонка по центру, всё в один столбец ===== */
.block-container { max-width: 480px !important; margin: 0 auto !important; padding: 1rem 1rem 10rem 1rem !important; }
[data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; gap: 10px !important; }
[data-testid="stHorizontalBlock"] > :is([data-testid="stColumn"], [data-testid="column"]) {
  min-width: 100% !important; flex: 1 1 100% !important; width: 100% !important;
}
.st-key-kpis [data-testid="stHorizontalBlock"] > :is([data-testid="stColumn"], [data-testid="column"]) {
  min-width: calc(50% - 6px) !important; flex: 1 1 calc(50% - 6px) !important; width: auto !important;
}
h1.lv-title, .lv-title { font-size: 30px !important; }
[data-testid="stMetricValue"] { font-size: 20px !important; }
</style>
"""

BOTTOM_GLOW = """
<div class="lv-bottom">
  <div class="lv-glow"></div>
  <div class="lv-line"></div>
</div>
"""

LOGO_SVG = (
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M3 20l5-9 4 6 3-4 6 7z"/></svg>'
)

MAP_SVG = """
<svg viewBox="0 0 344 150" width="100%" height="150" xmlns="http://www.w3.org/2000/svg" style="display:block">
  <path d="M0 105 C60 75 110 115 170 85 S290 55 344 80" fill="none" class="lv-c"/>
  <path d="M0 80 C60 50 110 90 170 60 S290 30 344 55" fill="none" class="lv-c"/>
  <path d="M0 130 C60 100 110 140 170 110 S290 80 344 105" fill="none" class="lv-c"/>
  <path d="M0 55 C60 25 110 65 170 35 S290 5 344 30" fill="none" class="lv-c"/>
  <polygon points="120,50 200,38 225,85 150,108 112,82" class="lv-poly"/>
  <circle cx="170" cy="72" r="3.5" class="lv-dot"/>
</svg>
"""


def embed_html(html: str, height: int = 0):
    """Вставляет HTML/JS во фрейм. Новые версии Streamlit: st.iframe, старые: components.html
    (его уберут из новых версий, поэтому сначала пробуем st.iframe)."""
    if hasattr(st, "iframe"):
        try:
            return st.iframe(html, height=height)
        except Exception:
            pass
    return components.html(html, height=height)


def get_theme() -> str:
    """Текущая тема: 'light' или 'dark'. Запоминается в сессии и в адресе (?theme=dark)."""
    if "lv_theme" not in st.session_state:
        q = st.query_params.get("theme", "light")
        st.session_state["lv_theme"] = q if q in THEMES else "light"
    return st.session_state["lv_theme"]


def _flip_theme():
    new = "dark" if st.session_state.get("lv_theme", "light") == "light" else "light"
    st.session_state["lv_theme"] = new
    st.query_params["theme"] = new


def theme_toggle():
    """Круглая кнопка-иконка: луна в светлой теме, солнце в тёмной."""
    is_light = get_theme() == "light"
    st.button(
        "Сменить тему",
        key="lv_theme_toggle",
        icon=":material/dark_mode:" if is_light else ":material/light_mode:",
        help="Тёмная тема" if is_light else "Светлая тема",
        on_click=_flip_theme,
    )


def apply_styles(theme: str | None = None, max_width: int = 760, phone: bool = False):
    """Вызывать один раз в начале app.py, сразу после st.set_page_config.
    Без аргумента берёт тему из кнопки-переключателя (по умолчанию светлая).
    max_width — ширина колонки контента в пикселях (760 для узкой страницы, 1200 для широкой).
    phone=True — принудительно «телефонный» вид (узкая колонка, один столбец)."""
    t = THEMES[theme or get_theme()]
    vars_css = "\n".join(f"  --lv-{k}: {v};" for k, v in t.items())
    vars_css += "\n  --lv-grad: linear-gradient(90deg, #4285F4, #9B72CB, #D96570, #F4A261, #4285F4, #9B72CB);"
    st.markdown(CSS.replace("/*VARS*/", vars_css), unsafe_allow_html=True)
    st.markdown(EXTRA_CSS, unsafe_allow_html=True)
    if max_width != 760:
        st.markdown(f"<style>.block-container {{ max-width: {int(max_width)}px !important; }}</style>",
                    unsafe_allow_html=True)
    if phone:
        st.markdown(PHONE_CSS, unsafe_allow_html=True)
    st.markdown(BOTTOM_GLOW, unsafe_allow_html=True)


def header():
    """Шапка: логотип слева, кнопка смены темы справа."""
    left, right = st.columns([6, 1], vertical_alignment="center")
    with left:
        st.markdown(
            f'<div class="lv-header"><div class="lv-logo">{LOGO_SVG}<span>LandVision</span></div></div>',
            unsafe_allow_html=True,
        )
    with right:
        theme_toggle()


def enable_swipe_tabs():
    """Свайп влево/вправо переключает st.tabs на телефоне и планшете.
    Работает и с вложенными вкладками: сначала листается самый внутренний ряд,
    а на его краю — внешний. Не срабатывает на таблицах, слайдерах, картах,
    полях ввода и самом ряду вкладок."""
    embed_html(
        """
<script>
(function () {
  const doc = window.parent.document;
  if (doc.__lvSwipe) return;
  doc.__lvSwipe = true;
  let x0 = null, y0 = null;
  doc.addEventListener('touchstart', function (e) {
    x0 = e.touches[0].clientX; y0 = e.touches[0].clientY;
  }, { passive: true });
  doc.addEventListener('touchend', function (e) {
    if (x0 === null) return;
    const dx = e.changedTouches[0].clientX - x0;
    const dy = e.changedTouches[0].clientY - y0;
    x0 = null;
    if (Math.abs(dx) < 60 || Math.abs(dx) < Math.abs(dy) * 1.5) return;
    if (e.target.closest('[data-testid="stDataFrame"], [data-testid="stDeckGlJsonChart"], [data-baseweb="slider"], [data-baseweb="tab-list"], iframe, canvas, input, textarea')) return;
    let panel = e.target.closest('[data-baseweb="tab-panel"]');
    while (panel) {
      const root = panel.parentElement;
      const list = root && root.querySelector('[data-baseweb="tab-list"]');
      if (list) {
        const tabs = Array.from(list.querySelectorAll('[role="tab"]'));
        const i = tabs.findIndex(function (t) { return t.getAttribute('aria-selected') === 'true'; });
        const n = i + (dx < 0 ? 1 : -1);
        if (i >= 0 && n >= 0 && n < tabs.length) { tabs[n].click(); return; }
      }
      panel = root ? root.closest('[data-baseweb="tab-panel"]') : null;
    }
  }, { passive: true });
})();
</script>
""",
        height=0,
    )


def hero(eyebrow: str, before: str, gradient_word: str, subtitle: str):
    st.markdown(
        f'<p class="lv-eyebrow">{eyebrow}</p>'
        f'<h1 class="lv-title">{before} <span class="lv-grad">{gradient_word}</span></h1>'
        f'<p class="lv-sub">{subtitle}</p>',
        unsafe_allow_html=True,
    )


def map_card(tag: str = "Участок 12 · 4,8 га"):
    st.markdown(
        f'<div class="lv-card">{MAP_SVG}<div class="lv-map-tag">{tag}</div></div>',
        unsafe_allow_html=True,
    )
