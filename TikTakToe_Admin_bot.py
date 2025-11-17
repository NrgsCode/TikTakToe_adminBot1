from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
import logging

# تنظیمات لاگ
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# اطلاعات ربات و کانال
BOT_TOKEN = "8540693401:AAEWql24Uo4tBDvD-ar76WcnHotHi0YlQGY"
CHANNEL_ID = "@TikTakToe_admin"  # یا آیدی عددی کانال

async def forward_to_channel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user = update.effective_user
        user_info = f"👤 کاربر: {user.first_name}"
        if user.username:
            user_info += f" (@{user.username})"
        
        # ارسال پیام به کانال
        await context.bot.send_message(
            chat_id=CHANNEL_ID,
            text=f"{user_info}\n\n📩 پیام:\n{update.message.text}"
        )
        
        # تأیید دریافت پیام به کاربر
        await update.message.reply_text("✅ پیام شما دریافت و به ادمین ارسال شد.")
        
    except Exception as e:
        logging.error(f"خطا در ارسال پیام: {e}")
        await update.message.reply_text("❌ متأسفانه در ارسال پیام مشکلی پیش آمد.")

def main():
    try:
        # ایجاد اپلیکیشن
        application = Application.builder().token(BOT_TOKEN).build()
        
        # افزودن هندلر برای پیام‌های متنی
        application.add_handler(
            MessageHandler(
                filters.TEXT & ~filters.COMMAND, 
                forward_to_channel
            )
        )
        
        logging.info("ربات در حال اجراست...")
        
        # شروع ربات
        application.run_polling()
        
    except Exception as e:
        logging.error(f"خطا در اجرای ربات: {e}")

if __name__ == "__main__":
    main()