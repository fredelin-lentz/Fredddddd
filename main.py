import os
import requests
import pandas as pd
from flask import Flask
from threading import Thread
from telegram import ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters

# --- SYSTÈME DE PORT DYNAMIQUE ---
app = Flask('')

@app.route('/')
def home():
    return "Bot en ligne !"

def run():
    # Détecte automatiquement le port (8080, 5000, ou autre)
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run)
    t.start()

# --- CONFIGURATION ---
TOKEN = "7901381319:AAH3F9JI1-Wz2nOymgfJgiRFSgSNgrGv5Wo"
SYMBOLE = "BTCUSDT"

def get_analysis():
    url = f"https://api.binance.com/api/v3/klines?symbol={SYMBOLE}&interval=1m&limit=100"
    data = requests.get(url).json()
    df = pd.DataFrame(data, columns=['Time', 'Open', 'High', 'Low', 'Close', 'Vol', 'x', 'y', 'z', 'a', 'b', 'c'])
    df['Close'] = df['Close'].astype(float)
    
    # RSI Rapide
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    perte = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rsi = 100 - (100 / (1 + (gain / perte))).iloc[-1]
    
    return df['Close'].iloc[-1], rsi

async def start(update, context):
    btn = [[KeyboardButton("🔍 ANALYSER BTC")]]
    await update.message.reply_text("✅ Bot Fred_Elin prêt !", reply_markup=ReplyKeyboardMarkup(btn, resize_keyboard=True))

async def handle_message(update, context):
    if update.message.text == "🔍 ANALYSER BTC":
        prix, rsi = get_analysis()
        signal = "⏳ NEUTRE"
        if rsi < 30: signal = "🟢 ACHAT (CALL)"
        if rsi > 70: signal = "🔴 VENTE (PUT)"
        await update.message.reply_text(f"💰 BTC: {prix:.2f}$\n📊 RSI: {rsi:.1f}\n\n{signal}")

if __name__ == '__main__':
    keep_alive() # Indispensable pour l'hébergement
    bot = ApplicationBuilder().token(TOKEN).build()
    bot.add_handler(CommandHandler("start", start))
    bot.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
    bot.run_polling()