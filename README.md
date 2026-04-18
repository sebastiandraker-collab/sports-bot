# 🤖 Sports Prediction Telegram Bot

Bot de predicciones deportivas con IA (Claude) integrada.

## Comandos disponibles
- `/start` — Menú principal con ligas y partidos
- `/picks` — Picks de alta confianza del día
- `/parlay` — Parlay combinado del día
- Cualquier mensaje de texto → respondido por Claude IA

## Deploy en Railway (GRATIS)

### 1. Crear el bot en Telegram
1. Abrí Telegram y buscá @BotFather
2. Enviá `/newbot`
3. Elegí un nombre: `Sports Prediction Bot`
4. Elegí un username: `mi_sports_bot`
5. Copiá el TOKEN que te da

### 2. Deploy en Railway
1. Entrá a https://railway.app y creá cuenta con GitHub
2. "New Project" → "Deploy from GitHub repo"
3. Subí este código a un repo de GitHub
4. En Railway, agregá las variables de entorno:
   - `TELEGRAM_TOKEN` = tu token de BotFather
   - `ANTHROPIC_KEY`  = tu API key de Anthropic
5. ¡Deploy automático!

### 3. Alternativa: Render.com
1. https://render.com → New Web Service
2. Conectá tu repo
3. Build Command: `pip install -r requirements.txt`
4. Start Command: `python bot.py`
5. Agregá las env vars igual

## Variables de entorno requeridas
```
TELEGRAM_TOKEN=tu_token_aqui
ANTHROPIC_KEY=tu_anthropic_key_aqui
```

## Funcionalidades
- 🏴󠁧󠁢󠁥󠁮󠁧󠁿 Premier League
- 🇮🇹 Serie A  
- 🇩🇪 Bundesliga
- 🏆 Copa Libertadores
- 📊 Stats: forma, xG, posesión, H2H, bajas
- 🤖 IA: análisis profundo por partido con Claude
- 🎯 Parlay del día con cuotas estimadas
- 💬 Chat libre con el agente IA
