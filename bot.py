import os
import json
from datetime import datetime
import anthropic
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    ContextTypes, MessageHandler, filters
)

# ── CONFIG ──────────────────────────────────────────────────
TELEGRAM_TOKEN  = os.getenv("TELEGRAM_TOKEN", "TU_TELEGRAM_TOKEN_AQUI")
ANTHROPIC_KEY   = os.getenv("ANTHROPIC_KEY",  "TU_ANTHROPIC_KEY_AQUI")

client = anthropic.Anthropic(api_key=ANTHROPIC_KEY)

# ── DATOS REALES 18 ABR 2026 ─────────────────────────────────
MATCHES = [
    {
        "id": 1, "liga": "Premier League", "emoji": "🏴󠁧󠁢󠁥󠁮󠁧󠁿",
        "home": "Chelsea", "away": "Manchester United", "hora": "21:00",
        "stats": {
            "forma_home": ["D","D","D","D","P"],
            "forma_away": ["P","P","G","P","G"],
            "goles_home": 1.66, "goles_away": 1.78,
            "xg_home": 1.14, "xg_away": 1.27,
            "pos_home": 47, "pos_away": 53,
            "over25": "80% / 100%",
            "h2h": "Chelsea 18G - 25E - 23G Man Utd (78 partidos)",
            "bajas": "Man Utd: Dorgu (tendón), Maguire (suspendido), L.Martínez (expulsado)",
            "tabla": "Chelsea 6°-48pts | Man Utd 3°-55pts",
        },
        "pred": {
            "prob1": 33, "probX": 28, "prob2": 39,
            "pick": "Manchester United o Empate (X2)",
            "pick2": "Over 2.5 goles",
            "confianza": "Medio",
            "cuota": "Man Utd ~2.05 | X ~3.40 | Chelsea ~3.10",
            "score": "1-1 o 1-2 Man Utd",
        }
    },
    {
        "id": 2, "liga": "Premier League", "emoji": "🏴󠁧󠁢󠁥󠁮󠁧󠁿",
        "home": "Newcastle United", "away": "AFC Bournemouth", "hora": "16:00",
        "stats": {
            "forma_home": ["G","G","G","G","E"],
            "forma_away": ["G","E","P","G","E"],
            "goles_home": 1.9, "goles_away": 1.4,
            "xg_home": 1.8, "xg_away": 1.1,
            "pos_home": 54, "pos_away": 46,
            "over25": "70% / 55%",
            "h2h": "Newcastle 15G - 10E - 8G Bournemouth",
            "bajas": "Sin grandes bajas reportadas",
            "tabla": "Newcastle 5°-zona Europa | Bournemouth 11°",
        },
        "pred": {
            "prob1": 58, "probX": 22, "prob2": 20,
            "pick": "Newcastle Gana (1)",
            "pick2": "Más de 2.5 goles",
            "confianza": "Alto",
            "cuota": "Newcastle ~1.65 | X ~3.80 | Bournemouth ~5.00",
            "score": "2-0 o 2-1 Newcastle",
        }
    },
    {
        "id": 3, "liga": "Premier League", "emoji": "🏴󠁧󠁢󠁥󠁮󠁧󠁿",
        "home": "Tottenham Hotspur", "away": "Brighton", "hora": "18:30",
        "stats": {
            "forma_home": ["G","P","G","E","P"],
            "forma_away": ["G","G","P","G","E"],
            "goles_home": 1.7, "goles_away": 1.6,
            "xg_home": 1.5, "xg_away": 1.6,
            "pos_home": 51, "pos_away": 55,
            "over25": "60% / 65%",
            "h2h": "Spurs 20G - 12E - 14G Brighton",
            "bajas": "Spurs: varios lesionados de larga data",
            "tabla": "Spurs 4°-zona Champions | Brighton 8°",
        },
        "pred": {
            "prob1": 42, "probX": 28, "prob2": 30,
            "pick": "Spurs 1X (no pierde)",
            "pick2": "Ambos marcan: Sí",
            "confianza": "Medio",
            "cuota": "Spurs ~2.10 | X ~3.30 | Brighton ~3.50",
            "score": "2-1 Spurs",
        }
    },
    {
        "id": 4, "liga": "Serie A", "emoji": "🇮🇹",
        "home": "Napoli", "away": "Lazio", "hora": "18:00",
        "stats": {
            "forma_home": ["G","G","G","E","G"],
            "forma_away": ["G","G","E","P","G"],
            "goles_home": 2.1, "goles_away": 1.5,
            "xg_home": 1.9, "xg_away": 1.1,
            "pos_home": 55, "pos_away": 45,
            "over25": "40% / 40%",
            "h2h": "Napoli 21G - 10E - 13G Lazio (44 partidos desde 2007)",
            "bajas": "Napoli: Lukaku, Di Lorenzo, Rrahmani (todos lesionados)",
            "tabla": "Napoli 2°-candidato título | Lazio 9°-44pts",
        },
        "pred": {
            "prob1": 55, "probX": 25, "prob2": 20,
            "pick": "Napoli Gana (1)",
            "pick2": "Menos de 2.5 goles",
            "confianza": "Alto",
            "cuota": "Napoli ~1.59 | X ~3.80 | Lazio ~5.50",
            "score": "2-0 o 1-0 Napoli",
        }
    },
    {
        "id": 5, "liga": "Serie A", "emoji": "🇮🇹",
        "home": "Roma", "away": "Atalanta", "hora": "20:45",
        "stats": {
            "forma_home": ["G","P","G","P","P"],
            "forma_away": ["P","G","G","E","E"],
            "goles_home": 1.8, "goles_away": 1.9,
            "xg_home": 1.6, "xg_away": 1.4,
            "pos_home": 52, "pos_away": 55,
            "over25": "31% / 33%",
            "h2h": "Atalanta ganó los últimos 4 H2H vs Roma",
            "bajas": "Roma: Dybala, Pellegrini, Wesley. Atalanta: Hien, Sulemana",
            "tabla": "Roma 6° | Atalanta 7° — ambos buscan Champions",
        },
        "pred": {
            "prob1": 42, "probX": 30, "prob2": 28,
            "pick": "Roma Gana (1) — invicta 9 partidos en casa",
            "pick2": "Menos de 2.5 goles",
            "confianza": "Medio",
            "cuota": "Roma ~2.00 | X ~3.40 | Atalanta ~3.80",
            "score": "1-0 Roma o 1-1",
        }
    },
    {
        "id": 6, "liga": "Bundesliga", "emoji": "🇩🇪",
        "home": "Hoffenheim", "away": "Borussia Dortmund", "hora": "15:30",
        "stats": {
            "forma_home": ["P","P","E","P","G"],
            "forma_away": ["G","G","P","G","E"],
            "goles_home": 1.2, "goles_away": 1.9,
            "xg_home": 1.1, "xg_away": 1.8,
            "pos_home": 44, "pos_away": 58,
            "over25": "55% / 60%",
            "h2h": "Dortmund 11G - 4E - 5G Hoffenheim (20 partidos)",
            "bajas": "Hoffenheim en zona de descenso y en crisis",
            "tabla": "Hoffenheim zona descenso | Dortmund busca Europa",
        },
        "pred": {
            "prob1": 22, "probX": 25, "prob2": 53,
            "pick": "Borussia Dortmund Gana (2)",
            "pick2": "Más de 2.5 goles",
            "confianza": "Alto",
            "cuota": "Hoffenheim ~3.80 | X ~3.50 | Dortmund ~1.90",
            "score": "1-3 o 0-2 Dortmund",
        }
    },
    {
        "id": 7, "liga": "Copa Libertadores", "emoji": "🏆",
        "home": "Flamengo", "away": "Ind. Medellín", "hora": "21:30",
        "stats": {
            "forma_home": ["G","G","G","E","G"],
            "forma_away": ["P","G","E","G","P"],
            "goles_home": 2.5, "goles_away": 1.2,
            "xg_home": 2.2, "xg_away": 0.9,
            "pos_home": 58, "pos_away": 42,
            "over25": "75% / 45%",
            "h2h": "Flamengo 3G - 0E - 0G Medellín",
            "bajas": "Medellín: viaje largo, plantilla desgastada",
            "tabla": "Flamengo campeón defensor | Medellín tapado Grupo A",
        },
        "pred": {
            "prob1": 72, "probX": 18, "prob2": 10,
            "pick": "Flamengo Gana (1)",
            "pick2": "Más de 2.5 goles",
            "confianza": "Alto",
            "cuota": "Flamengo ~1.35 | X ~4.50 | Medellín ~8.00",
            "score": "3-0 o 3-1 Flamengo",
        }
    },
    {
        "id": 8, "liga": "Copa Libertadores", "emoji": "🏆",
        "home": "Palmeiras", "away": "Sporting Cristal", "hora": "19:00",
        "stats": {
            "forma_home": ["G","G","G","G","G"],
            "forma_away": ["E","P","G","E","P"],
            "goles_home": 2.8, "goles_away": 1.0,
            "xg_home": 2.5, "xg_away": 0.7,
            "pos_home": 60, "pos_away": 40,
            "over25": "85% / 35%",
            "h2h": "Palmeiras 4G - 1E - 0G Cristal",
            "bajas": "Sporting Cristal: plantilla limitada para nivel Copa",
            "tabla": "Palmeiras candidato título | Cristal tapado Grupo F",
        },
        "pred": {
            "prob1": 85, "probX": 10, "prob2": 5,
            "pick": "Palmeiras Handicap -1.5",
            "pick2": "Más de 3.5 goles",
            "confianza": "Alto",
            "cuota": "Palmeiras -1.5 ~1.80 | Palmeiras 1 ~1.20",
            "score": "4-0 o 3-0 Palmeiras",
        }
    },
]

PARLAY = {
    "picks": [
        "✅ Napoli Gana (1) — Serie A",
        "✅ Flamengo Gana (1) — Copa Libertadores",
        "✅ Palmeiras Handicap -1.5 — Copa Libertadores",
        "✅ Newcastle Gana (1) — Premier League",
        "✅ Dortmund Gana (2) — Bundesliga",
    ],
    "cuota": "~5.5x — 6.0x",
    "nota": "Apostar con responsabilidad. Solo picks de alta confianza."
}

# ── HELPERS ─────────────────────────────────────────────────
def forma_str(forma):
    iconos = {"G": "🟢", "E": "🟡", "P": "🔴"}
    return " ".join(iconos.get(r, "⚪") for r in forma)

def conf_emoji(c):
    return {"Alto": "🟢", "Medio": "🟡", "Bajo": "🔴"}.get(c, "⚪")

def match_summary(m):
    p = m["pred"]
    s = m["stats"]
    return (
        f"{m['emoji']} *{m['liga']}* — {m['hora']}\n"
        f"*{m['home']} vs {m['away']}*\n\n"
        f"📊 Probabilidades: `{p['prob1']}% — {p['probX']}% — {p['prob2']}%`\n"
        f"🏠 Forma local: {forma_str(s['forma_home'])}\n"
        f"✈️ Forma visit: {forma_str(s['forma_away'])}\n"
        f"⚽ Goles/partido: `{s['goles_home']} vs {s['goles_away']}`\n"
        f"🎯 xG esperado: `{s['xg_home']} vs {s['xg_away']}`\n\n"
        f"{conf_emoji(p['confianza'])} *Pick:* {p['pick']}\n"
        f"📌 *Alternativo:* {p['pick2']}\n"
        f"💰 *Cuotas est.:* {p['cuota']}\n"
        f"🏅 *Score probable:* {p['score']}\n"
        f"🚑 *Bajas:* {s['bajas']}"
    )

def match_full_stats(m):
    p = m["pred"]
    s = m["stats"]
    return (
        f"📊 *ESTADÍSTICAS COMPLETAS*\n"
        f"{m['emoji']} {m['liga']} | {m['hora']}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"⚔️ *{m['home']} vs {m['away']}*\n\n"
        f"*FORMA (últimos 5)*\n"
        f"🏠 {m['home']}: {forma_str(s['forma_home'])}\n"
        f"✈️ {m['away']}: {forma_str(s['forma_away'])}\n\n"
        f"*ESTADÍSTICAS*\n"
        f"• Posesión: `{s['pos_home']}% vs {s['pos_away']}%`\n"
        f"• Goles/partido: `{s['goles_home']} vs {s['goles_away']}`\n"
        f"• xG esperado: `{s['xg_home']} vs {s['xg_away']}`\n"
        f"• Over 2.5: `{s['over25']}`\n\n"
        f"*H2H HISTORIAL*\n"
        f"• {s['h2h']}\n\n"
        f"*TABLA*\n"
        f"• {s['tabla']}\n\n"
        f"*BAJAS*\n"
        f"• {s['bajas']}\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"*PREDICCIÓN*\n"
        f"• Prob 1/X/2: `{p['prob1']}% / {p['probX']}% / {p['prob2']}%`\n"
        f"{conf_emoji(p['confianza'])} Pick: *{p['pick']}*\n"
        f"📌 Alternativo: {p['pick2']}\n"
        f"💰 Cuotas: {p['cuota']}\n"
        f"🏅 Score probable: *{p['score']}*"
    )

# ── AI ANALYSIS via Claude ───────────────────────────────────
def ask_claude(question, context=""):
    """Responde preguntas con Claude + contexto de los partidos"""
    matches_ctx = json.dumps(MATCHES, ensure_ascii=False, indent=2)
    system = f"""Eres un experto analista de apuestas deportivas y estadísticas de fútbol.
Hoy es 18 de abril de 2026. Tenés acceso a los siguientes datos de partidos de hoy:

{matches_ctx}

Responde en español, de forma concisa y directa. Usa emojis relevantes.
Siempre aclará que las apuestas implican riesgo."""

    resp = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=500,
        system=system,
        messages=[{"role": "user", "content": question}]
    )
    return resp.content[0].text

# ── KEYBOARDS ────────────────────────────────────────────────
def liga_keyboard():
    ligas = {}
    for m in MATCHES:
        ligas.setdefault(m["liga"], []).append(m)

    rows = []
    for liga, ms in ligas.items():
        emoji = ms[0]["emoji"]
        rows.append([InlineKeyboardButton(
            f"{emoji} {liga} ({len(ms)} partidos)",
            callback_data=f"liga_{liga}"
        )])
    rows.append([InlineKeyboardButton("🎯 Parlay del día", callback_data="parlay")])
    rows.append([InlineKeyboardButton("🤖 Preguntarle a la IA", callback_data="ask_ai")])
    return InlineKeyboardMarkup(rows)

def matches_keyboard(liga):
    ms = [m for m in MATCHES if m["liga"] == liga]
    rows = [[InlineKeyboardButton(
        f"{m['home']} vs {m['away']} — {m['hora']}",
        callback_data=f"match_{m['id']}"
    )] for m in ms]
    rows.append([InlineKeyboardButton("⬅️ Volver", callback_data="start")])
    return InlineKeyboardMarkup(rows)

def match_keyboard(match_id):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📊 Ver estadísticas completas", callback_data=f"stats_{match_id}")],
        [InlineKeyboardButton("🤖 Analizar con IA", callback_data=f"ai_{match_id}")],
        [InlineKeyboardButton("⬅️ Volver", callback_data="start")],
    ])

# ── HANDLERS ─────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "⚽ *Sports Prediction Bot*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"📅 {datetime.now().strftime('%d/%m/%Y')}\n"
        f"📌 {len(MATCHES)} partidos disponibles hoy\n\n"
        "Seleccioná una liga para ver los partidos y predicciones:"
    )
    if update.callback_query:
        await update.callback_query.edit_message_text(text, parse_mode="Markdown", reply_markup=liga_keyboard())
    else:
        await update.message.reply_text(text, parse_mode="Markdown", reply_markup=liga_keyboard())

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "start":
        await start(update, context)

    elif data.startswith("liga_"):
        liga = data[5:]
        ms = [m for m in MATCHES if m["liga"] == liga]
        emoji = ms[0]["emoji"] if ms else ""
        text = f"{emoji} *{liga}* — {len(ms)} partidos hoy\nElegí un partido:"
        await query.edit_message_text(text, parse_mode="Markdown", reply_markup=matches_keyboard(liga))

    elif data.startswith("match_"):
        mid = int(data[6:])
        m = next(x for x in MATCHES if x["id"] == mid)
        await query.edit_message_text(
            match_summary(m),
            parse_mode="Markdown",
            reply_markup=match_keyboard(mid)
        )

    elif data.startswith("stats_"):
        mid = int(data[6:])
        m = next(x for x in MATCHES if x["id"] == mid)
        await query.edit_message_text(
            match_full_stats(m),
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🤖 Analizar con IA", callback_data=f"ai_{mid}")],
                [InlineKeyboardButton("⬅️ Volver", callback_data=f"match_{mid}")],
            ])
        )

    elif data.startswith("ai_"):
        mid = int(data[3:])
        m = next(x for x in MATCHES if x["id"] == mid)
        await query.edit_message_text("🤖 Analizando con IA...", parse_mode="Markdown")
        analysis = ask_claude(
            f"Dame un análisis profundo del partido {m['home']} vs {m['away']} "
            f"de hoy. Incluí contexto táctico, pick final y nivel de riesgo."
        )
        await query.edit_message_text(
            f"🤖 *Análisis IA — {m['home']} vs {m['away']}*\n\n{analysis}",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("⬅️ Volver al partido", callback_data=f"match_{mid}")],
            ])
        )

    elif data == "parlay":
        picks_text = "\n".join(PARLAY["picks"])
        text = (
            "🎯 *PARLAY DEL DÍA — 18 ABR 2026*\n"
            "━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{picks_text}\n\n"
            f"💰 Cuota combinada estimada: *{PARLAY['cuota']}*\n\n"
            f"⚠️ _{PARLAY['nota']}_"
        )
        await query.edit_message_text(
            text, parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🤖 Analizar parlay con IA", callback_data="ai_parlay")],
                [InlineKeyboardButton("⬅️ Volver", callback_data="start")],
            ])
        )

    elif data == "ai_parlay":
        await query.edit_message_text("🤖 Analizando parlay con IA...")
        analysis = ask_claude(
            "Analizá el parlay del día: Napoli Gana + Flamengo Gana + "
            "Palmeiras -1.5 + Newcastle Gana + Dortmund Gana. "
            "¿Cuál es el punto más débil? ¿Recomendarías alguna variante?"
        )
        await query.edit_message_text(
            f"🤖 *Análisis del Parlay*\n\n{analysis}",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("⬅️ Volver", callback_data="parlay")],
            ])
        )

    elif data == "ask_ai":
        context.user_data["waiting_question"] = True
        await query.edit_message_text(
            "🤖 *Modo consulta IA activado*\n\n"
            "Escribí tu pregunta sobre cualquier partido de hoy.\n"
            "Ejemplo: _¿Cuál es el mejor pick del día?_\n"
            "_¿Qué partido tiene más riesgo?_\n"
            "_Dame un acumulador de 3 picks seguros_",
            parse_mode="Markdown"
        )

async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Maneja mensajes de texto libres — los pasa a Claude"""
    if context.user_data.get("waiting_question"):
        context.user_data["waiting_question"] = False
        await update.message.reply_text("🤖 Consultando al agente...")
        try:
            answer = ask_claude(update.message.text)
            await update.message.reply_text(
                answer,
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🏠 Menú principal", callback_data="start")],
                ])
            )
        except Exception as e:
            await update.message.reply_text(f"Error: {str(e)}")
    else:
        # Responde igual con IA a cualquier mensaje
        await update.message.reply_text("🤖 Consultando al agente...")
        try:
            answer = ask_claude(update.message.text)
            await update.message.reply_text(answer, parse_mode="Markdown")
        except Exception as e:
            await update.message.reply_text(f"Error al consultar IA: {str(e)}")

async def picks_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Resumen rápido de todos los picks de alta confianza"""
    altos = [m for m in MATCHES if m["pred"]["confianza"] == "Alto"]
    lines = ["🟢 *PICKS DE ALTA CONFIANZA — HOY*\n"]
    for m in altos:
        lines.append(
            f"{m['emoji']} *{m['home']} vs {m['away']}* ({m['hora']})\n"
            f"   Pick: {m['pred']['pick']}\n"
            f"   Score: {m['pred']['score']} | Cuota: {m['pred']['cuota'].split('|')[0].strip()}\n"
        )
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")

async def parlay_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    picks_text = "\n".join(PARLAY["picks"])
    text = (
        "🎯 *PARLAY DEL DÍA*\n\n"
        f"{picks_text}\n\n"
        f"💰 Cuota combinada: *{PARLAY['cuota']}*\n"
        f"⚠️ _{PARLAY['nota']}_"
    )
    await update.message.reply_text(text, parse_mode="Markdown")

# ── MAIN ─────────────────────────────────────────────────────
def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start",  start))
    app.add_handler(CommandHandler("picks",  picks_command))
    app.add_handler(CommandHandler("parlay", parlay_command))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))

    print("🤖 Bot iniciado. Esperando mensajes...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
