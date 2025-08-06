import requests
from telegram.ext import Application, ContextTypes
import logging

# --- لاگ‌گیری برای دیدن خطاها ---
logging.basicConfig(
    format='%(asctime)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# --- !!!!!!!!!!! مشخصات خودت رو اینجا با دقت وارد کن !!!!!!!!!!! ---
# توکن رباتی که از BotFather گرفتی
TELEGRAM_TOKEN = "8095798876:AAHNJm7-bfpvdm-AWEj7GBLyCXBubPiYENU" 

# شناسه کانالت (عدد منفی)
CHANNEL_ID = -1002508417995 

# کلید API که از سایت FinancialModelingPrep گرفتی
FMP_API_KEY = "0RURgsL3Ac03LUneT15RLPTq25KrNTAP"
# --------------------------------------------------------------------

# یک متغیر برای نگهداری آخرین قیمت ارسال شده
last_posted_price = None

def get_gold_price_data():
    """قیمت طلا رو با استفاده از API می‌گیره"""
    try:
        url = f"https://financialmodelingprep.com/api/v3/quote-short/GCUSD?apikey={FMP_API_KEY}"
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        if not data:
            logging.error("API جوابی برنگرداند.")
            return None
            
        current_price = data[0]['price']
        return f"💰 قیمت لحظه‌ای هر انس طلا: ${current_price:,.2f}"

    except Exception as e:
        logging.error(f"خطا در گرفتن قیمت از API: {e}")
        return None

async def post_price_if_changed(context: ContextTypes.DEFAULT_TYPE) -> None:
    """قیمت جدید رو چک می‌کنه و فقط در صورت تغییر، در کانال پست می‌کنه"""
    global last_posted_price
    price_message = get_gold_price_data()
    
    if price_message and price_message != last_posted_price:
        await context.bot.send_message(chat_id=CHANNEL_ID, text=price_message)
        last_posted_price = price_message
        logging.info(f"قیمت جدید پست شد: {price_message}")
    else:
        logging.info("قیمت تغییر نکرده یا در دسترس نیست.")

def main() -> None:
    """ربات رو اجرا می‌کنه"""
    application = Application.builder().token(TELEGRAM_TOKEN).build()
    job_queue = application.job_queue
    job_queue.run_repeating(post_price_if_changed, interval=60, first=10)
    print("ربات حرفه‌ای با منبع API در حال اجراست...")
    application.run_polling()

if __name__ == "__main__":
    main()