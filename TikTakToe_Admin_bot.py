from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes, CommandHandler
import logging
import os
from datetime import datetime

# تنظیمات لاگ برای Railway
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# اطلاعات ربات و کانال - استفاده از متغیرهای محیطی Railway
BOT_TOKEN = os.environ.get('BOT_TOKEN', "8540693401:AAEWql24Uo4tBDvD-ar76WcnHotHi0YlQGY")
CHANNEL_ID = os.environ.get('CHANNEL_ID', "@TikTakToe_admin")

# دیکشنری برای ذخیره وضعیت کاربران
user_states = {}

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دستور شروع ربات"""
    welcome_text = """
🤖 **به ربات TikTakToe خوش آمدید!**

📝 شما می‌توانید:
• پیام‌های خود را برای ادمین ارسال کنید
• عکس و فایل ارسال کنید
• از دستور /help کمک بگیرید

پیام خود را ارسال کنید...
    """
    await update.message.reply_text(welcome_text, parse_mode='Markdown')

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دستور راهنما"""
    help_text = """
🆘 **راهنمای ربات**

📤 **ارسال پیام:** 
فقط پیام خود را بنویسید و ارسال کنید

📎 **پشتیبانی از:**
• متن 📝
• عکس 📸  
• فایل 📁

⚡ **دستورات:**
/start - شروع ربات
/help - راهنما
/status - وضعیت ربات
    """
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """بررسی وضعیت ربات"""
    user_count = len(user_states)
    status_text = f"""
📊 **وضعیت ربات**

👥 کاربران فعال: {user_count}
🕒 زمان اجرا: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
✅ وضعیت: فعال
    """
    await update.message.reply_text(status_text, parse_mode='Markdown')

async def forward_to_channel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ارسال پیام کاربر به کانال"""
    try:
        user = update.effective_user
        user_id = user.id
        
        # ذخیره اطلاعات کاربر
        user_states[user_id] = {
            'name': user.first_name,
            'username': user.username,
            'last_active': datetime.now()
        }
        
        user_info = f"👤 کاربر: {user.first_name} (آیدی: {user_id})"
        if user.username:
            user_info += f" | @{user.username}"
        
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # بررسی نوع پیام
        if update.message.text:
            # پیام متنی
            message_to_channel = f"{user_info}\n⏰ زمان: {timestamp}\n📝 پیام:\n{update.message.text}"
            await context.bot.send_message(
                chat_id=CHANNEL_ID,
                text=message_to_channel
            )
            
        elif update.message.photo:
            # پیام عکس
            caption = update.message.caption or "بدون توضیح"
            message_to_channel = f"{user_info}\n⏰ زمان: {timestamp}\n📸 عکس با توضیح:\n{caption}"
            await context.bot.send_photo(
                chat_id=CHANNEL_ID,
                photo=update.message.photo[-1].file_id,
                caption=message_to_channel
            )
            
        elif update.message.document:
            # پیام فایل
            caption = update.message.caption or "بدون توضیح"
            message_to_channel = f"{user_info}\n⏰ زمان: {timestamp}\n📎 فایل با توضیح:\n{caption}"
            await context.bot.send_document(
                chat_id=CHANNEL_ID,
                document=update.message.document.file_id,
                caption=message_to_channel
            )
        
        # تأیید دریافت پیام به کاربر
        await update.message.reply_text("ممنون بابت وقتی که گذاشتی♡\n✅ پیام شما دریافت و به ادمین ارسال شد.")
        
        # لاگ کردن فعالیت
        logging.info(f"پیام از کاربر {user.first_name} (ID: {user_id}) ارسال شد")
        
    except Exception as e:
        logging.error(f"خطا در ارسال پیام: {e}")
        await update.message.reply_text("❌ متأسفانه در ارسال پیام مشکلی پیش آمد.")

def main():
    try:
        # بررسی وجود متغیرهای ضروری
        if not BOT_TOKEN or BOT_TOKEN == "8540693401:AAEWql24Uo4tBDvD-ar76WcnHotHi0YlQGY":
            logging.warning("⚠️  از توکن پیشفرض استفاده می‌شود. برای تولید بهتر است از متغیر محیطی استفاده کنید.")
        
        # ایجاد اپلیکیشن
        application = Application.builder().token(BOT_TOKEN).build()
        
        # افزودن هندلرهای دستورات
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(CommandHandler("help", help_command))
        application.add_handler(CommandHandler("status", status_command))
        
        # افزودن هندلر برای پیام‌های متنی
        application.add_handler(
            MessageHandler(
                filters.TEXT & ~filters.COMMAND, 
                forward_to_channel
            )
        )
        
        # هندلر برای رسانه‌ها
        application.add_handler(
            MessageHandler(
                filters.PHOTO | filters.DOCUMENT, 
                forward_to_channel
            )
        )
        
        logging.info("🤖 ربات TikTakToe در حال اجراست...")
        logging.info(f"📢 کانال مقصد: {CHANNEL_ID}")
        logging.info(f"🔑 توکن: {BOT_TOKEN[:10]}...")
        
        # شروع ربات
        application.run_polling()
        
    except Exception as e:
        logging.error(f"خطا در اجرای ربات: {e}")

if __name__ == "__main__":
    main()