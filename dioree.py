import requests
import re
import random
import SignerPy
import concurrent.futures
import time
import os
import webbrowser
import threading
import asyncio
from telegram import Update, Bot, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackContext, CallbackQueryHandler



a1 = '\x1b[1;35m'
a2 = '\x1b[1;34m'
a3 = '\x1b[1;32m'
a4 = '\x1b[1;33m'
a5 = '\x1b[1;36m'
W = '\x1b[0m'
P = '\x1b[1;97m'
B = '\x1b[1;94m'
O = '\x1b[1;96m'
Z = '\x1b[1;30m'
X = '\x1b[1;33m'
F = '\x1b[2;32m'
Z = '\x1b[1;31m'
L = '\x1b[1;95m'
C = '\x1b[2;35m'
A = '\x1b[2;39m'
P = '\x1b[38;5;231m'
J = '\x1b[38;5;208m'
J1 = '\x1b[38;5;202m'
J2 = '\x1b[38;5;203m'
J21 = '\x1b[38;5;204m'
J22 = '\x1b[38;5;209m'
F1 = '\x1b[38;5;76m'
C1 = '\x1b[38;5;120m'
P1 = '\x1b[38;5;150m'
P2 = '\x1b[38;5;190m'
a1 = '\x1b[1;35m'  
a2 = '\x1b[1;34m'  
a3 = '\x1b[1;32m'   
a4 = '\x1b[1;33m'  
a5 = '\x1b[1;36m'  
RED = '\x1b[1;31m'  
ORANGE = '\x1b[38;5;208m'  
W = '\x1b[0m'

# إعدادات البوت
TELEGRAM_TOKEN = "8293239742:AAHUbjzZ6QOOeuyG4B_7WMUZan6fNlyh2GU"
ADMIN_IDS = []  # أضف أي دي المشرفين هنا

# متغيرات البوت
user_sessions = {}

def main():
    """الدالة الرئيسية - تشغيل البوت مباشرة"""
    print(f"{a3}✅ تم تشغيل الكود بنجاح!{W}")
    print(f"{a2}🤖 جاري تشغيل بوت التليجرام...{W}")
    start_telegram_bot()

# وظائف بوت التليجرام
async def start_command(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    if ADMIN_IDS and user_id not in ADMIN_IDS:
        await update.message.reply_text("❌ ليس لديك صلاحية لاستخدام هذا البوت.")
        return
    
    keyboard = [
        [InlineKeyboardButton("🎥 إخفاء الفيديوهات", callback_data="hide_videos")],
        [InlineKeyboardButton("👥 إلغاء المتابعة", callback_data="unfollow")],
        [InlineKeyboardButton("🔗 استخراج السيشن", callback_data="get_session")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "🤖 **مرحباً بك في بوت TikTok**\n\n"
        "اختر أحد الخيارات أدناه:",
        reply_markup=reply_markup
    )

async def button_handler(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    if ADMIN_IDS and user_id not in ADMIN_IDS:
        await query.message.reply_text("❌ ليس لديك صلاحية لاستخدام هذا البوت.")
        return
    
    data = query.data
    
    if data == "hide_videos":
        user_sessions[user_id] = "waiting_session_hide"
        await query.edit_message_text(
            "🎥 **إخفاء الفيديوهات**\n\n"
            "يرجى إرسال الـ Session ID:"
        )
    
    elif data == "unfollow":
        user_sessions[user_id] = "waiting_session_unfollow"
        await query.edit_message_text(
            "👥 **إلغاء المتابعة**\n\n"
            "يرجى إرسال الـ Session ID:"
        )
    
    elif data == "get_session":
        session_instructions = (
            "🔗 **طريقة استخراج Session ID**\n\n"
            "1. افتح هذا الرابط في المتصفح:\n"
            "https://vm.tiktok.com/ZSky7XAvV/\n\n"
            "2. سجل الدخول بحساب TikTok الخاص بك\n"
            "3. انسخ الـ Session ID الذي سيظهر لك\n"
            "4. أرسله هنا لاستخدامه في البوت\n\n"
            "📝 **ملاحظة session_keyيبدو مثل:\n"
            "`a1b2c3d4e5f6g7h8i9j0...`"
        )
        await query.edit_message_text(session_instructions)

async def handle_message(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    if ADMIN_IDS and user_id not in ADMIN_IDS:
        await update.message.reply_text("❌ ليس لديك صلاحية لاستخدام هذا البوت.")
        return
    
    if user_id in user_sessions:
        session_id = update.message.text.strip()
        user_state = user_sessions[user_id]
        
        if user_state == "waiting_session_hide":
            await update.message.reply_text("🔄 جاري بدء إخفاء الفيديوهات...")
            del user_sessions[user_id]
            
            # تشغيل العملية في thread منفصل
            thread = threading.Thread(target=run_hide_videos_telegram, args=(session_id, update.effective_chat.id))
            thread.daemon = True
            thread.start()
        
        elif user_state == "waiting_session_unfollow":
            await update.message.reply_text("🔄 جاري بدء إلغاء المتابعة...")
            del user_sessions[user_id]
            
            # تشغيل العملية في thread منفصل
            thread = threading.Thread(target=run_unfollow_telegram, args=(session_id, update.effective_chat.id))
            thread.daemon = True
            thread.start()
    else:
        # إذا لم يكن في وضع انتظار، عرض القائمة
        keyboard = [
            [InlineKeyboardButton("🎥 إخفاء الفيديوهات", callback_data="hide_videos")],
            [InlineKeyboardButton("👥 إلغاء المتابعة", callback_data="unfollow")],
            [InlineKeyboardButton("🔗 استخراج السيشن", callback_data="get_session")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(
            "🤖 **اختر أحد الخيارات:**",
            reply_markup=reply_markup
        )

def run_unfollow_telegram(session_id, chat_id):
    """تشغيل عملية إلغاء المتابعة وإرسال النتائج للتليجرام"""
    try:
        # إنشاء event loop جديد
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        bot = Bot(token=TELEGRAM_TOKEN)
        
        async def send_telegram_message(text):
            try:
                await bot.send_message(chat_id=chat_id, text=text)
            except Exception as e:
                print(f"خطأ في إرسال الرسالة: {e}")
        
        # إرسال رسالة البدء
        loop.run_until_complete(send_telegram_message("🔄 بدء عملية إلغاء المتابعة..."))
        
        # تشغيل العملية الأصلية والحصول على النتيجة
        result = start_unfollow_process_with_result(session_id)
        
        # إرسال نتيجة العملية
        if "tamamlandı" in result.lower() or "تم" in result:
            success_msg = f"✅ **تم الإنجاز بنجاح!**\n\n{result}"
        else:
            success_msg = f"❌ **حدث خطأ:**\n{result}"
            
        loop.run_until_complete(send_telegram_message(success_msg))
        
    except Exception as e:
        print(f"خطأ في run_unfollow_telegram: {e}")

def run_hide_videos_telegram(session_id, chat_id):
    """تشغيل عملية إخفاء الفيديوهات وإرسال النتائج للتليجرام"""
    try:
        # إنشاء event loop جديد
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        bot = Bot(token=TELEGRAM_TOKEN)
        
        async def send_telegram_message(text):
            try:
                await bot.send_message(chat_id=chat_id, text=text)
            except Exception as e:
                print(f"خطأ في إرسال الرسالة: {e}")
        
        # إرسال رسالة البدء
        loop.run_until_complete(send_telegram_message("🔄 بدء عملية إخفاء الفيديوهات..."))
        
        # تشغيل العملية الأصلية والحصول على النتيجة
        result = start_hide_videos_with_result(session_id)
        
        # إرسال نتيجة العملية
        if "tamamlandı" in result.lower() or "تم" in result:
            success_msg = f"✅ **تم الإنجاز بنجاح!**\n\n{result}"
        else:
            success_msg = f"❌ **حدث خطأ:**\n{result}"
            
        loop.run_until_complete(send_telegram_message(success_msg))
        
    except Exception as e:
        print(f"خطأ في run_hide_videos_telegram: {e}")

def start_telegram_bot():
    if TELEGRAM_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN_HERE":
        print("❌ يرجى إعداد TELEGRAM_TOKEN أولاً!")
        return
    
    try:
        application = Application.builder().token(TELEGRAM_TOKEN).build()
        
        # إضافة handlers
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(CallbackQueryHandler(button_handler))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        
        print(f"{a3}✅ تم تشغيل البوت بنجاح!{W}")
        print(f"{a2}🤖 البوت يعمل الآن...{W}")
        application.run_polling()
        
    except Exception as e:
        print(f"{RED}❌ فشل في تشغيل البوت: {e}{W}")


# •> Telegram; @ofsofs / @v1418


# إضافة دوال جديدة لإرجاع النتائج
def start_unfollow_process_with_result(session_id):
    """نسخة معدلة من start_unfollow_process ترجع النتيجة"""
    device_id = str(random.randint(10**18, 10**19 - 1))
    cookies = {
        'sid_tt': session_id,
        'sessionid': session_id,
        'sessionid_ss': session_id,
    }
    session = requests.Session()
    session.cookies.update(cookies)

    try:
        user_id, sec_user_id = get_account_info(cookies)
        print("Hesap bilgileri alındı.")
    except:
        error_msg = "Hesap bilgileri alınamadı, sessionid'i kontrol edin"
        print(error_msg)
        return error_msg

    headers = generate_signed_headers(device_id, cookies)
    count = 0
    
    while True:
        matches = get_following(user_id, sec_user_id, headers, session)
        if not matches:
            result = f"The cancellation process has been completed.  {count} unfolowing  ."
            print(result)
            return result

        with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
            futures = []
            for sec_uid, uid in matches:
                futures.append(executor.submit(unfollow_user, uid, sec_uid, headers, cookies))

            for future in concurrent.futures.as_completed(futures):
                if future.result():
                    count += 1
                    print(f"{count} unfollowed from the account", end='\r')

def start_hide_videos_with_result(session_id):
    """نسخة معدلة من start_hide_videos ترجع النتيجة"""
    cookie = {
        "sid_tt": session_id,
        "sessionid": session_id,
        "sessionid_ss": session_id,
    }
    session = requests.session()
    session.cookies.update(cookie)
    
    counter = 0
    used_aweme_ids = set()

    while True:
        try:
            aweme_ids, headers = get_aweme_id(session, cookie)

            aweme_id = None
            for aid in aweme_ids:
                if aid not in used_aweme_ids:
                    aweme_id = aid
                    used_aweme_ids.add(aid)
                    break

            if aweme_id is None:
                result = f"Transaction completed! Total {counter} video hidden "
                print(result)
                return result

            uncollect_aweme(aweme_id, session, headers)
            counter += 1
            
            if counter % 10 == 0:
                print(f"Gizlenen videolar: {counter}")
            

        except ValueError as ve:
            if str(ve) == "Kayıtlı video bulunamadı.":
                result = f"Transaction completed! Total {counter} video hidden"
                print(result)
                return result
            else:
                error_msg = f"Hata: {ve}"
                print(error_msg)
                return error_msg

        except Exception as e:
            error_msg = f"Hata: {e}"
            print(error_msg)
            return error_msg


    
    
def generate_signed_headers(device_id, cookies):
    params = {
        "device_id": device_id,
        "os_version": "9",
        "app_version": "37.8.5"
    }
    signed = SignerPy.sign(params=params, cookie=cookies)
    return {
        'User-Agent': 'com.zhiliaoapp.musically/2023701040 (Linux; U; Android 9; ar; ASUS_I003DD; Build/PI;tt-ok/3.12.13.4-tiktok)',
        'x-ss-req-ticket': signed['x-ss-req-ticket'],
        'x-ladon': signed['x-ladon'],
        'x-khronos': signed['x-khronos'],
        'x-argus': signed['x-argus'],
        'x-gorgon': signed['x-gorgon'],
    }

def get_account_info(cookies):
    url = "https://www.tiktok.com/passport/web/account/info/?WebIdLastTime=1745948418&aid=1459&app_language=ar&app_name=tiktok_web&device_platform=web_mobile&referer=https%3A%2F%2Fwww.tiktok.com%2F&region=TR"
    headers = {'user-agent': 'Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Mobile Safari/537.36'}
    res = requests.get(url, headers=headers, cookies=cookies, timeout=10)
    data = res.json()["data"]
    return data["user_id"], data["sec_user_id"]





def get_following(user_id, sec_user_id, headers, session):
    url = f"https://api22-normal-c-alisg.tiktokv.com/aweme/v1/user/following/list/?user_id={user_id}&sec_user_id={sec_user_id}&max_time=0&count=40&offset=0&source_type=1&address_book_access=1&page_token&live_sort_by=1&device_platform=android&os=android&ssmix=a&_rticket=1753184870041&cdid=1e5c1ae9-5cf8-4879-95f0-5edde2352b57&channel=googleplay&aid=1233&app_name=musical_ly&version_code=370104&version_name=37.1.4&manifest_version_code=2023701040&update_version_code=2023701040&ab_version=37.1.4&resolution=900*1600&dpi=300&device_type=ASUS_I003DD&device_brand=Asus&language=ar&os_api=28&os_version=9&ac=wifi&is_pad=0&current_region=TR&app_type=normal&sys_region=TR&last_install_time=1753113273&mcc_mnc=41840&timezone_name=Europe%2FShanghai&residence=TR&app_language=ar&carrier_region=TR&timezone_offset=28800&host_abi=arm64-v8a&locale=ar&ac2=wifi&uoo=0&op_region=TR&build_number=37.1.4&region=TR&ts=1753174069&iid=7528875149459736327&device_id=7528874837760067090&openudid=52eca32979e92633"
    response = session.get(url, headers=headers)
    return re.findall(r'"sec_uid":"(.*?)".*?"uid":"(.*?)"', response.text)

def unfollow_user(uid, sec_uid, headers, cookies):
    url = f"https://api22-normal-c-alisg.tiktokv.com/aweme/v1/commit/follow/user/?user_id={uid}&sec_user_id={sec_uid}&type=0&channel_id=-1&from=0&from_pre=31&action_time=1753185504510&is_network_available=true&device_platform=android&os=android&ssmix=a&_rticket=1753185504517&cdid=1e5c1ae9-5cf8-4879-95f0-5edde2352b57&channel=googleplay&aid=1233&app_name=musical_ly&version_code=370104&version_name=37.1.4&manifest_version_code=2023701040&update_version_code=2023701040&ab_version=37.1.4&resolution=900*1600&dpi=300&device_type=ASUS_I003DD&device_brand=Asus&language=ar&os_api=28&os_version=9&ac=wifi&is_pad=0&current_region=TR&app_type=normal&sys_region=TR&last_install_time=1753113273&mcc_mnc=41840&timezone_name=Europe%2FShanghai&residence=TR&app_language=ar&carrier_region=TR&timezone_offset=28800&host_abi=arm64-v8a&locale=ar&ac2=wifi&uoo=0&op_region=TR&build_number=37.1.4&region=TR&ts=1753174704&iid=7528875149459736327&device_id=7528874837760067090&openudid=52eca32979e92633"
    try:
        requests.get(url, headers=headers, cookies=cookies)
        return True
    except:
        return False

def start_unfollow_process(session_id):
    device_id = str(random.randint(10**18, 10**19 - 1))
    cookies = {
        'sid_tt': session_id,
        'sessionid': session_id,
        'sessionid_ss': session_id,
    }
    session = requests.Session()
    session.cookies.update(cookies)

    try:
        user_id, sec_user_id = get_account_info(cookies)
        print("Hesap bilgileri alındı.")
    except:
        print("Hesap bilgileri alınamadı, sessionid'i kontrol edin")
        return

    headers = generate_signed_headers(device_id, cookies)
    count = 0
    
    while True:
        matches = get_following(user_id, sec_user_id, headers, session)
        if not matches:
            print(f"İşlem tamamlandı! Toplam {count} takipten çıkıldı.")
            break

        with concurrent.futures.ThreadPoolExecutor(max_workers=100) as executor:
            futures = []
            for sec_uid, uid in matches:
                futures.append(executor.submit(unfollow_user, uid, sec_uid, headers, cookies))

            for future in concurrent.futures.as_completed(futures):
                if future.result():
                    count += 1
                    print(f"{count} hesaptan takipten çıkıldı", end='\r')


def get_aweme_id(session, cookie):
    device_id = str(random.randint(10**18, 10**19 - 1))
    url = "https://api22-normal-c-alisg.tiktokv.com/aweme/v1/aweme/listcollection/?sov_client_enable=1&cursor=0&count=20&device_platform=android&os=android&ssmix=a&_rticket=1753228150910&cdid=1e5c1ae9-5cf8-4879-95f0-5edde2352b57&channel=googleplay&aid=1233&app_name=musical_ly&version_code=370104&version_name=37.1.4&manifest_version_code=2023701040&update_version_code=2023701040&ab_version=37.1.4&resolution=1600*900&dpi=300&device_type=ASUS_I003DD&device_brand=Asus&language=ar&os_api=28&os_version=9&ac=wifi&is_pad=0&current_region=TR&app_type=normal&sys_region=TR&last_install_time=1753113273&mcc_mnc=41840&timezone_name=Europe%2FShanghai&residence=TR&app_language=ar&carrier_region=TR&timezone_offset=28800&host_abi=arm64-v8a&locale=ar&ac2=wifi&uoo=0&op_region=TR&build_number=37.1.4&region=TR&ts=1753221731&iid=7528875149459736327&device_id=7528874837760067090&openudid=52eca32979e92633"
    params = {"device_id": device_id, "os_version": "9", "app_version": "37.8.5"}
    H = SignerPy.sign(params=params, cookie=cookie)
    headers = {
        'User-Agent': "com.zhiliaoapp.musically/2023701040 (Linux; U; Android 9; ar; ASUS_I003DD; Build/PI;tt-ok/3.12.13.4-tiktok)",
        'x-ss-req-ticket': H['x-ss-req-ticket'],
        'x-ladon': H['x-ladon'],
        'x-khronos': H['x-khronos'],
        'x-argus': H['x-argus'],
        'x-gorgon': H['x-gorgon'],
    }
    response = session.get(url, headers=headers)
    data = response.json()
    aweme_list = data.get('aweme_list', [])
    if not aweme_list:
        raise ValueError("Kayıtlı video bulunamadı.")
    aweme_ids = [item['aweme_id'] for item in aweme_list]
    return aweme_ids, headers
    

def uncollect_aweme(aweme_id, session, headers):
    url = f"https://api22-normal-c-alisg.tiktokv.com/aweme/v1/aweme/collect/?aweme_id={aweme_id}&action=0&collect_privacy_setting=0&device_platform=android&os=android&ssmix=a&_rticket=1753230028147&cdid=1e5c1ae9-5cf8-4879-95f0-5edde2352b57&channel=googleplay&aid=1233&app_name=musical_ly&version_code=370104&version_name=37.1.4&manifest_version_code=2023701040&update_version_code=2023701040&ab_version=37.1.4&resolution=1600*900&dpi=300&device_type=ASUS_I003DD&device_brand=Asus&language=ar&os_api=28&os_version=9&ac=wifi&is_pad=0&current_region=TR&app_type=normal&sys_region=TR&last_install_time=1753113273&mcc_mnc=41840&timezone_name=Europe%2FShanghai&residence=TR&app_language=ar&carrier_region=TR&timezone_offset=28800&host_abi=arm64-v8a&locale=ar&ac2=wifi&uoo=0&op_region=TR&build_number=37.1.4&region=TR&ts=1753223608&iid=7528875149459736327&device_id=7528874837760067090&openudid=52eca32979e92633"
    response = session.get(url, headers=headers)
    return response.text

def start_hide_videos(session_id):
    cookie = {
        "sid_tt": session_id,
        "sessionid": session_id,
        "sessionid_ss": session_id,
    }
    session = requests.session()
    session.cookies.update(cookie)
    
    counter = 0
    used_aweme_ids = set()

    while True:
        try:
            aweme_ids, headers = get_aweme_id(session, cookie)

            aweme_id = None
            for aid in aweme_ids:
                if aid not in used_aweme_ids:
                    aweme_id = aid
                    used_aweme_ids.add(aid)
                    break

            if aweme_id is None:
                print(f"İşlem tamamlandı! Toplam {counter} video gizlendi")
                break

            uncollect_aweme(aweme_id, session, headers)
            counter += 1
            
            if counter % 10 == 0:
                print(f"Gizlenen videolar: {counter}")
            

        except ValueError as ve:
            if str(ve) == "Kayıtlı video bulunamadı.":
                print(f"İşlem tamamlandı! Toplam {counter} video gizlendi")
                break
            else:
                print(f"gg")
                break

        except Exception as e:
            print(f"gg")
            break

if __name__ == "__main__":
    main()