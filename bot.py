import os, json, threading, time, datetime
from flask import Flask
import telebot
from telebot import types
import io, requests
from PIL import Image, ImageDraw
from pymongo import MongoClient
MONGO_URI = os.environ.get("MONGO_URI")
mongo_client = MongoClient(MONGO_URI) if MONGO_URI else None
mongo_db = mongo_client["telegram_bot_db"] if mongo_client else None
app = Flask(__name__)
@app.route('/')
def home():
    return "Bot is Live!"
threading.Thread(target=lambda: app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000))), daemon=True).start()
BOT_TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = 7189081595
UPI_ID = "6296272384-2@axl"
UPI_NAME = "KOUSHIK"

stock_carrom = {"1D":[],"3D":[],"7D":[],"15D":[],"30D":[]}
stock_8ball = {"1D":[],"3D":[],"7D":[],"15D":[],"30D":[]}
user_balance = {}; user_country = {}; user_plan = {}
pending_add = {}; pending_admin = {}; pending_buy = {}
pending_funds = {}; pending_utr = {}; used_utrs = set()
price = {"1D":25,"3D":50,"7D":100,"15D":170,"30D":270}
vip_price = {"1D":15,"3D":30,"7D":60,"15D":110,"30D":180}
vip_mode_users = set()
vip_users = set()
vip_sales = {}
vip_monthly = {}
vip_monthly_keys = {}
vip_month = ""
vip_expiry = {}
purchase_history = {}
def save_data():
    if mongo_db is not None: mongo_db["data"].update_one({"_id":"main"}, {"$set":{"bal":user_balance,"country":user_country,"plan":user_plan,"carrom":stock_carrom,"ball":stock_8ball,"price":price,"vip_users":list(vip_users),"vip_sales":vip_sales,"vip_monthly":vip_monthly,"vip_monthly_keys":vip_monthly_keys,"vip_month":vip_month,"purchase_history":purchase_history}}, upsert=True)
    try:
        with open("data.json","w",encoding="utf-8") as f:
            json.dump({"bal":user_balance,"country":user_country,"plan":user_plan,"carrom":stock_carrom,"ball":stock_8ball,"price":price,"vip_users":list(vip_users),"vip_sales":vip_sales,"vip_monthly":vip_monthly,"vip_monthly_keys":vip_monthly_keys,"vip_month":vip_month,"purchase_history":purchase_history},f,ensure_ascii=False)
    except: pass

def load_data():
    global user_balance,user_country,user_plan,stock_carrom,stock_8ball,price,vip_users,vip_sales,vip_monthly,vip_monthly_keys,vip_month,purchase_history
    try:
        with open("data.json","r",encoding="utf-8") as f:
            d=json.load(f)
            user_balance=d.get("bal",{})
            user_country=d.get("country",{})
            user_plan=d.get("plan",{})
                                                
                                                
            price=d.get("price",price)
            vip_users=set(d.get("vip_users",[]))
            vip_sales=d.get("vip_sales",{})
            vip_monthly=d.get("vip_monthly",{})
            vip_month=d.get("vip_month","")
    except: pass

load_data()
if mongo_db is not None: m=mongo_db["data"].find_one({"_id":"main"}) or {}; user_balance=m.get("bal",user_balance); user_country=m.get("country",user_country); user_plan=m.get("plan",user_plan); stock_carrom=m.get("carrom",stock_carrom); stock_8ball=m.get("ball",stock_8ball); price=m.get("price",price); vip_users=set(m.get("vip_users",list(vip_users))); vip_sales=m.get("vip_sales",vip_sales); vip_monthly=m.get("vip_monthly",vip_monthly); vip_monthly_keys=m.get("vip_monthly_keys",vip_monthly_keys); vip_month=m.get("vip_month",vip_month)
purchase_history=m.get("purchase_history",purchase_history)
try: vip_monthly_keys=json.load(open("data.json")).get("vip_monthly_keys",{})
except: pass
bot = telebot.TeleBot(BOT_TOKEN)
@bot.message_handler(func=lambda m: m.text == "❌ Cancel")
def cancel_top(m):
    bot.send_message(m.chat.id, "❌ Cancel ho gaya.\n\n🏠 Main Menu:", reply_markup=types.ReplyKeyboardMarkup(keyboard=[[types.KeyboardButton("🚀 Buy Plan")], [types.KeyboardButton("📦 Stock"), types.KeyboardButton("➕ Add Funds")], [types.KeyboardButton("💰 Balance"), types.KeyboardButton("📁 Get Files")], [types.KeyboardButton("🧾 Purchase History")]], resize_keyboard=True))
@bot.callback_query_handler(func=lambda c: c.data and "cancel" in c.data.lower())
def cancel_qr(c):
    bot.answer_callback_query(c.id)
    bot.send_message(c.message.chat.id, "❌ Cancel ho gaya.\n\n🏠 Main Menu:", reply_markup=types.ReplyKeyboardMarkup(keyboard=[[types.KeyboardButton("🚀 Buy Plan")], [types.KeyboardButton("📦 Stock"), types.KeyboardButton("➕ Add Funds")], [types.KeyboardButton("💰 Balance"), types.KeyboardButton("📁 Get Files")], [types.KeyboardButton("🧾 Purchase History")]], resize_keyboard=True))
    return
@bot.message_handler(commands=['makevip'])
def makevip_cmd(m):
    if m.from_user.id != ADMIN_ID:
        bot.reply_to(m, "❌ Only Admin")
        return
    try:
        target = int(m.text.split()[1])
    except:
        bot.reply_to(m, "Use: /makevip <user_id>")
        return
    if target in vip_users:
        bot.reply_to(m, "⚠️ Ye user pehle se VIP hai!")
        return
    vip_users.add(target)
    now = datetime.datetime.now()
    if now.month == 12:
        nxt = datetime.datetime(now.year + 1, 1, 1)
    else:
        nxt = datetime.datetime(now.year, now.month + 1, 1)
    vip_expiry[str(target)] = 9999999999
    vip_sales[str(target)] = 0
    save_data()
    bot.reply_to(m, f"✅ {target} ko VIP bana diya gaya, jab tak tum cancel nahi karoge tab tak rahega")
    try:
        bot.send_message(target, "🎉 Tum VIP Reseller ban gaye ho! Jab tak tum cancel nahi karoge tab tak VIP rahega. 3000+ sell karne par Top 3 Bonus milega.")
    except:
        pass
@bot.message_handler(commands=['vipbalance'])
def vipbalance_cmd(m):
    if m.from_user.id != ADMIN_ID:
        bot.reply_to(m, "❌ Only Admin")
        return
    if not vip_users:
        bot.reply_to(m, "Kono VIP nei")
        return
    txt = "💰 VIP BALANCE - ADMIN\n\n"
    total_bal = 0
    total_sale = 0
    total_add = 0
    for i, uid in enumerate(sorted(vip_users), 1):
        bal = user_balance.get(str(uid), 0)
        sale = vip_monthly.get(str(uid), 0)
        add = float(bal) + float(sale)
        total_bal += float(bal)
        total_sale += float(sale)
        total_add += float(add)
        txt += f"{i}. {uid}\nAdd: {add} Rs - Sale: {sale} Rs - Bal: {bal} Rs\n\n"
    txt += f"Total Add: {total_add} Rs\nTotal Sale: {total_sale} Rs\nTotal Bal: {total_bal} Rs"
    bot.reply_to(m, txt)
@bot.message_handler(commands=['vipleader'])
def vipleader_cmd(m):
    if m.from_user.id != ADMIN_ID:
        bot.reply_to(m, "❌ Only Admin")
        return
    if not vip_users:
        bot.reply_to(m, "Kono VIP nei")
        return
    sorted_vips = sorted(vip_users, key=lambda x: vip_monthly_keys.get(str(x), 0), reverse=True)
    txt = "🏆 VIP LEADERBOARD - ADMIN\n\n"
    for i, uid in enumerate(sorted_vips, 1):
        sale = vip_monthly.get(str(uid), 0); keys = vip_monthly_keys.get(str(uid), 0)
        status = "✅ Bonus Pabe" if sale >= 3000 else "❌ 3000 Hoyni"
        txt += f"{i}. {uid} - {keys} Key - {sale} Taka - {status}\n"
    bot.reply_to(m, txt)
@bot.message_handler(commands=['myrank'])
def myrank_cmd(m):
    uid = m.from_user.id
    if uid not in vip_users and str(uid) not in vip_users:
        bot.reply_to(m, "Tum VIP / Reseller nahi ho, isliye rank nahi dekh sakte.")
        return
    sorted_vips = sorted(vip_users, key=lambda x: vip_monthly_keys.get(str(x), 0), reverse=True)
    rank = 0
    for i, u in enumerate(sorted_vips, 1):
        if str(u) == str(uid):
            rank = i
            break
    sale = vip_monthly.get(str(uid), 0)
    keys = vip_monthly_keys.get(str(uid), 0)
    status = "✅ Bonus Milega" if sale >= 3000 else "❌ 3000 Nahi Hua"
    bot.reply_to(m, f"🏆 Tumhara Rank: {rank} No.\n{keys} Key - {sale} rupees - {status}")
@bot.message_handler(commands=['prize'])
def prize_cmd(m):
    uid = str(m.from_user.id)
    if uid not in [str(x) for x in vip_users] and m.from_user.id != ADMIN_ID:
        bot.reply_to(m, "❌ Sirf VIP Seller dekh sakte hai")
        return
    sorted_vips = sorted(vip_users, key=lambda x: vip_monthly_keys.get(str(x), 0), reverse=True)
    txt = "🏆 VIP SELLER PRIZE - IS MAHINE\n\n"
    txt += "🥇 1st Hoga - 400 Rupya (PhonePe)\n"
    txt += "🥈 2nd Hoga - 300 Rupya (PhonePe)\n"
    txt += "🥉 3rd Hoga - 200 Rupya (PhonePe)\n\n"
    txt += "📌 Rule: Mahine me 3000 Rupya se zyada sell karna hoga\n"
    txt += "3000 se kam hoga to koi prize nahi milega\n\n"
    my_sale = vip_monthly.get(str(uid), 0)
    my_keys = vip_monthly_keys.get(str(uid), 0)
    txt += f"\n👉 Tumhara Sell: {my_keys} Key -  {my_sale} Rupya"
    bot.reply_to(m, txt)
@bot.callback_query_handler(func=lambda c: c.data=="cancel_funds")
def cancel_funds_handler(c):
    try:
        bot.answer_callback_query(c.id)
    except:
        pass
    try:
        bot.delete_message(c.message.chat.id, c.message.message_id)
        bot.delete_message(c.message.chat.id, c.message.message_id - 1)
    except:
        try:
            bot.edit_message_caption("❌ Cancel ho gaya.", c.message.chat.id, c.message.message_id)
        except:
            pass
        bot.send_message(c.message.chat.id, "❌ Cancel ho gaya.\n\n🏠 Main Menu:", reply_markup=types.ReplyKeyboardMarkup(keyboard=[[types.KeyboardButton("🚀 Buy Plan"), types.KeyboardButton("📦 Stock")], [types.KeyboardButton("➕ Add Funds"), types.KeyboardButton("💰 Balance")], [types.KeyboardButton("📁 Get Files")], [types.KeyboardButton("🧾 Purchase History")], [types.KeyboardButton("👑 Admin Panel")]], resize_keyboard=True))
@bot.message_handler(func=lambda m: m.text=="👑 Admin Panel")
def admin_panel(m):
    if str(m.from_user.id)!=str(ADMIN_ID):
        return
    bot.send_message(m.chat.id, "👑 Admin Panel", reply_markup=types.ReplyKeyboardMarkup(keyboard=[["➕ Add Stock", "➖ Delete Stock"], ["👑 Make VIP", "💎 Make Reseller"], ["❌ Cancel VIP", "❌ Cancel Reseller"], ["💰 Add Balance", "💵 Set Price"], ["📢 Broadcast", "📊 Stats"], ["📦 Check Stock", "⬅️ Back to Main"]], resize_keyboard=True))   
@bot.message_handler(func=lambda m: m.text and (str(m.from_user.id) in pending_add or m.from_user.id in pending_add or str(m.chat.id) in pending_add or m.chat.id in pending_add))
def handle_add_ids_top(m):
    uid = None
    for k in [m.from_user.id, str(m.from_user.id), m.chat.id, str(m.chat.id)]:
        if k in pending_add:
            uid = k
            break
    if uid is None:
        return
    game, day = pending_add.pop(uid)
    ids = [x.strip() for x in m.text.split("\n") if x.strip()]
    if "CARROM" in game:
        stock_carrom.setdefault(day, []).extend(ids)
    else:
        stock_8ball.setdefault(day, []).extend(ids)
    save_data()
    bot.send_message(m.chat.id, f"✅ Added {len(ids)} keys to {game} {day}", reply_markup=main_kb())
app = Flask(__name__)
@app.route('/')
def home(): return "KOUSHIK LOGO FINAL LIVE"

def get_price(uid, day):
    s=str(uid)
    if s==str(ADMIN_ID):
        if s in vip_mode_users: return vip_price.get(day,price.get(day)), "Vip pricing"
        else: return price.get(day), "Normal pricing (BOSS)"
    if user_plan.get(s,"FREE") in ["VIP","RESELLER"]: return vip_price.get(day,price.get(day)), "Vip pricing"
    return price.get(day), "Normal pricing"

def price_list_text(uid=None):
    s=str(uid) if uid else "0"
    if s==str(ADMIN_ID):
        if s in vip_mode_users: p=vip_price; medal=f"VIP/Reseller 👑 - /normal e {price['1D']}"
        else: p=price; medal=f"FREE (BOSS) 👑 - /vip e {vip_price['1D']}"
    elif user_plan.get(s,"FREE") in ["VIP","RESELLER"]: p=vip_price; medal="VIP/Reseller 👑"
    else: p=price; medal="FREE"
    return f"🎯 CARROM\n\n👑 Medal: {medal}\n\n📋 Price List\n• 1 Days - Rs.{p['1D']}\n• 3 Days - Rs.{p['3D']}\n• 7 Days - Rs.{p['7D']}\n• 15 Days - Rs.{p['15D']}\n• 30 Days - Rs.{p['30D']}"+ "\n\n🛒 Select a plan from the main menu to purchase."

def get_stock_text():
    def fmt(d):
        out=""
        for k in ["1D","3D","7D","15D","30D"]:
            c=len(d.get(k,[]))
            name=k.replace("1D","1 Days").replace("3D","3 Days").replace("7D","7 Days").replace("15D","15 Days").replace("30D","30 Days")
            out+=f"{'✅' if c>0 else '❌'} {name}: {c} keys\n"
        return out
    return f"📦 Live Stock Status\n━━━━━━━━━━━━\n\n🎯 CARROM\n{fmt(stock_carrom)}\n🎱 8 BALL POOL\n{fmt(stock_8ball)}"

def country_kb():
    m=types.InlineKeyboardMarkup()
    m.add(types.InlineKeyboardButton("🇮🇳 India",callback_data="country_India"))
    m.add(types.InlineKeyboardButton("🇧🇩 Bangladesh",callback_data="country_Bangladesh"))
    return m

def main_kb(uid=None):
    m=types.ReplyKeyboardMarkup(resize_keyboard=True,row_width=2)
    m.add(types.KeyboardButton("🚀 Buy 1 Days"),types.KeyboardButton("🚀 Buy 3 Days"))
    m.add(types.KeyboardButton("🚀 Buy 7 Days"),types.KeyboardButton("🚀 Buy 15 Days"))
    m.add(types.KeyboardButton("🚀 Buy 30 Days"),types.KeyboardButton("📦 Stock"))
    m.add(types.KeyboardButton("➕ Add Funds"),types.KeyboardButton("💰 Balance"))
    m.add(types.KeyboardButton("📁 Get Files"), types.KeyboardButton("📋 Purchase History"))
    if str(uid)==str(ADMIN_ID):
        m.add(types.KeyboardButton("👑 Admin Panel"))
    return m

def admin_kb():
    m=types.ReplyKeyboardMarkup(resize_keyboard=True,row_width=2)
    m.add(types.KeyboardButton("➕ Add Stock"),types.KeyboardButton("➖ Delete Stock"))
    m.add(types.KeyboardButton("👑 Make VIP"),types.KeyboardButton("💎 Make Reseller"))
    m.add(types.KeyboardButton("❌ Cancel VIP"),types.KeyboardButton("❌ Cancel Reseller"))
    m.add(types.KeyboardButton("💰 Add Balance"),types.KeyboardButton("💵 Set Price"))
    m.add(types.KeyboardButton("📢 Broadcast"),types.KeyboardButton("📊 Stats"))
    m.add(types.KeyboardButton("📦 Check Stock"),types.KeyboardButton("🔙 Back to Main"))
    return m

def add_stock_inline_kb():
    m=types.InlineKeyboardMarkup(row_width=2)
    m.add(types.InlineKeyboardButton("🎯 CARROM STOCK POLL",callback_data="addsel_GAME_CARROM"))
    m.add(types.InlineKeyboardButton("🎱 8BALL STOCK POLL",callback_data="addsel_GAME_8BALL"))
    return m

def add_stock_carrom_kb():
    m=types.InlineKeyboardMarkup(row_width=2)
    m.add(types.InlineKeyboardButton("🎯 CARROM 1D",callback_data="addsel_CARROM_1D"),types.InlineKeyboardButton("🎯 CARROM 3D",callback_data="addsel_CARROM_3D"))
    m.add(types.InlineKeyboardButton("🎯 CARROM 7D",callback_data="addsel_CARROM_7D"),types.InlineKeyboardButton("🎯 CARROM 15D",callback_data="addsel_CARROM_15D"))
    m.add(types.InlineKeyboardButton("🎯 CARROM 30D",callback_data="addsel_CARROM_30D"))
    m.add(types.InlineKeyboardButton("⬅️ Back",callback_data="addsel_BACK"))
    return m

def add_stock_8ball_kb():
    m=types.InlineKeyboardMarkup(row_width=2)
    m.add(types.InlineKeyboardButton("🎱 8BALL 1D",callback_data="addsel_8BALL_1D"),types.InlineKeyboardButton("🎱 8BALL 3D",callback_data="addsel_8BALL_3D"))
    m.add(types.InlineKeyboardButton("🎱 8BALL 7D",callback_data="addsel_8BALL_7D"),types.InlineKeyboardButton("🎱 8BALL 15D",callback_data="addsel_8BALL_15D"))
    m.add(types.InlineKeyboardButton("🎱 8BALL 30D",callback_data="addsel_8BALL_30D"))
    m.add(types.InlineKeyboardButton("⬅️ Back",callback_data="addsel_BACK"))
    return m

def buy_game_kb(day):
    m=types.InlineKeyboardMarkup(row_width=2)
    m.add(types.InlineKeyboardButton(f"🎯 CARROM {day}",callback_data=f"buy_CARROM_{day}"),types.InlineKeyboardButton(f"🎱 8 BALL {day}",callback_data=f"buy_8BALL_{day}"))
    return m

def confirm_kb():
    m=types.InlineKeyboardMarkup(row_width=2)
    m.add(types.InlineKeyboardButton("✅ Confirm",callback_data="confirm_yes"),types.InlineKeyboardButton("❌ Cancel",callback_data="confirm_no"))
    return m

def welcome_text(uid, first_name=None):
    s=str(uid)
    if not first_name: first_name="User"
    bal=user_balance.get(s,0)
    country=user_country.get(s,"India")
    plan="BOSS" if s==str(ADMIN_ID) else user_plan.get(s,"Bronze")
    a="🟪 Welcome to Koushik Gaming\n Purchase Bot!"
    b1=f"🪪 Name: {first_name}"
    b_id=f"📌 Chat ID: {s}"
    b2=f"🥉 Plan: {plan}"
    b3=f"💰 Balance: ₹{bal:.2f}"
    b4=f"🇮🇳 Country: {country}"
    b5="🔥 Select an option below to get started:"
    return chr(10).join(["",a,"",b1,b_id,b2,b3,b4,"",b5,""])

@bot.message_handler(commands=['start'])
def start_cmd(m):
    uid=str(m.from_user.id)
    if str(m.from_user.id)!=str(ADMIN_ID):bot.send_message(ADMIN_ID, f"Naya user bot me aaya hai!\nID:<code>{m.from_user.id}</code>\nUsername: @{m.from_user.username}", parse_mode="HTML")
    for d in [pending_add,pending_admin,pending_buy]:
        if uid in d: del d[uid]
    if uid not in user_balance: user_balance[uid]=0.0; save_data()
    if uid not in user_country: bot.send_message(m.chat.id,"🌍 Select country",reply_markup=country_kb())
    else:
        if str(m.from_user.id)==str(ADMIN_ID): user_plan[uid]="BOSS"; save_data()
        bot.send_message(m.chat.id,welcome_text(m.from_user.id, m.from_user.first_name),reply_markup=main_kb(uid))

@bot.message_handler(commands=['vip'])
def vip_cmd(m):
    if m.from_user.id != ADMIN_ID: return
    parts = m.text.split()
    target = parts[1] if len(parts) > 1 else str(m.from_user.id)
    vip_mode_users.add(target); save_data()
    if str(target) == str(ADMIN_ID): return
    bot.send_message(int(target), "🎉 Welcome to VIP Reseller! 👑\n🔥 Ab tumko low price me hack milega 💎\n😎 Enjoy karo!")
    bot.send_message(m.chat.id, f"✅ {target} ko VIP bana diya gya hai!")

@bot.message_handler(commands=['normal','boss'])
def normal_cmd(m):
    if m.from_user.id!=ADMIN_ID: return
    vip_mode_users.discard(str(m.from_user.id))
    bot.send_message(m.chat.id,f"✅ NORMAL MODE ON 👤\n\n{price_list_text(m.from_user.id)}",reply_markup=main_kb(str(m.from_user.id)))

@bot.message_handler(commands=['price'])
def price_cmd(m): bot.send_message(m.chat.id,price_list_text(m.from_user.id),reply_markup=main_kb(str(m.from_user.id)))

@bot.message_handler(commands=['support','help'])
def support_cmd(m):
    bot.send_message(m.chat.id, "🎧 Need Help?\n\nContact our admin for support:\n👤 @koushik_098\n\n⏰ We will reply as soon as possible!", reply_markup=main_kb(str(m.from_user.id)))

@bot.message_handler(commands=['admin'])
def admin_cmd(m):
    if m.from_user.id==ADMIN_ID:
        user_plan[str(m.from_user.id)]="BOSS"; save_data()
        bot.send_message(m.chat.id,"👑 BOSS FULL ADMIN PANEL",reply_markup=admin_kb())

@bot.callback_query_handler(func=lambda c: not c.data.startswith("pay_"))
def cb_handler(c):
    uid=str(c.from_user.id); data=c.data
    if data == "confirm_no":
        pending_buy.pop(uid, None)
        bot.answer_callback_query(c.id, "Cancelled!")
        bot.edit_message_text("❌ Cancelled.", c.message.chat.id, c.message.message_id)
        return
    if data.startswith("country_"):
        user_country[uid]="Bangladesh" if "Bangladesh" in data else "India"
        if str(c.from_user.id)==str(ADMIN_ID): user_plan[uid]="BOSS"
        save_data()
        try: bot.delete_message(c.message.chat.id,c.message.message_id)
        except:
            try: bot.edit_message_reply_markup(c.message.chat.id,c.message.message_id,reply_markup=None)
            except: pass
        try: bot.answer_callback_query(c.id,f"✅ {user_country[uid]}")
        except: pass
        bot.send_message(c.message.chat.id,welcome_text(c.from_user.id,c.from_user.first_name),reply_markup=main_kb(uid))
        return
    
    if data.startswith("addsel_"):
        if c.from_user.id != ADMIN_ID:
            bot.answer_callback_query(c.id, "Admin Only!")
            return

        tmp = data.replace("addsel_", "", 1)

        if tmp == "GAME_CARROM":
            bot.edit_message_text(
                "🎯 CARROM STOCK\nSelect Days:",
                c.message.chat.id,
                c.message.message_id,
                reply_markup=add_stock_carrom_kb()
            )
            return

        if tmp == "GAME_8BALL":
            bot.edit_message_text(
                "🎱 8 BALL STOCK\nSelect Days:",
                c.message.chat.id,
                c.message.message_id,
                reply_markup=add_stock_8ball_kb()
            )
            return

        if tmp == "BACK":
            bot.edit_message_text(
                "👇 Select Stock Type:",
                c.message.chat.id,
                c.message.message_id,
                reply_markup=add_stock_inline_kb()
            )
            return

        if tmp.startswith("CARROM_"):
            game = "CARROM"
            day = tmp.replace("CARROM_", "", 1)

        elif tmp.startswith("8BALL_"):
            game = "8BALL"
            day = tmp.replace("8BALL_", "", 1)

        else:
            bot.answer_callback_query(c.id, "Invalid Selection!")
            return

        if day not in ["1D", "3D", "7D", "15D", "30D"]:
            bot.answer_callback_query(c.id, "Invalid Days!")
            return

        pending_add[uid] = (game, day)

        bot.send_message(
            c.message.chat.id,
            f"✅ {game} {day} Selected\nNow send IDs"
        )
        bot.answer_callback_query(c.id)
        return
        
    if data == "buy":
        bot.send_message(c.message.chat.id, "🎁 Select Plan:", reply_markup=buyday_kb())
        return
    if data.startswith("buyday_"):
        day = data.replace("buyday_","",1)
        bot.send_message(c.message.chat.id, f"🎁 {day} Plan Selected\n🎮 Select a Game:", reply_markup=buy_game_kb(day))
        return

    if data.startswith("buy_"):
        bot.edit_message_reply_markup(
        chat_id=c.message.chat.id,
        message_id=c.message.message_id,
        reply_markup=None
                )
        _,game,day=data.split("_")
        stock_list=stock_carrom.get(day,[]) if "CARROM" in game else stock_8ball.get(day,[])  
        p,price_type=get_price(c.from_user.id,day)
        if len(stock_list)==0:
            bot.send_message(c.message.chat.id,f"❌ {game} {day} Out of Stock",reply_markup=main_kb(uid))
            return
        pending_buy[uid]=(game,day)
        duration_text=day.replace("1D","1 Days").replace("3D","3 Days").replace("7D","7 Days").replace("15D","15 Days").replace("30D","30 Days")
        txt = f"🛒 Confirm Purchase\n\n🎯 Game: {game}\n⏰ Duration: {duration_text}\n💰 Price: ₹{p:.2f} ({price_type})\n📦 Stock: {len(stock_list)} keys available\n\n👉 Tap ✅ Confirm to proceed or ❌ Cancel to abort."
        bot.send_message(c.message.chat.id,txt,reply_markup=confirm_kb())
        return
    if data=="confirm_yes":
        bot.edit_message_reply_markup(
    chat_id=c.message.chat.id,
    message_id=c.message.message_id,
    reply_markup=None
    )
        if uid not in pending_buy: return
        game,day=pending_buy[uid]; p,_=get_price(c.from_user.id,day); bal=user_balance.get(uid,0)
        stock_list=stock_carrom.get(day,[]) if "CARROM" in game else stock_8ball.get(day,[])
        if len(stock_list)==0:
            bot.send_message(c.message.chat.id,f"❌ {game} {day} Out of Stock",reply_markup=ReplyKeyboardRemove())
            del pending_buy[uid]
            return
        if bal < p:
            bot.send_message(c.message.chat.id,f"❌ Insufficient Balance!\n\n💰 Required: ₹{p:.2f}\n💰 Your Balance: ₹{bal:.2f}\n\n➕ Top up via ➕ Add Funds.",reply_markup=main_kb(uid))
            del pending_buy[uid]
            return
        key=stock_list.pop(0); user_balance[uid]=bal-p
        if "CARROM" in game: stock_carrom[day]=stock_list
        else: stock_8ball[day]=stock_list
        if uid in globals().get("vip_users", []) or str(uid) in [str(x) for x in globals().get("vip_users", [])]:
            vip_monthly[str(uid)] = vip_monthly.get(str(uid), 0) + p
            vip_monthly_keys[str(uid)] = vip_monthly_keys.get(str(uid), 0) + 1
        _dk = str(uid)+"_"+day
        _old = globals().get("vip_day_stats", {}).get(_dk, [0,0])
        globals().setdefault("vip_day_stats", {})[_dk] = [_old[0]+1, _old[1]+p]
        hist = globals().setdefault("purchase_history", {})
        hist.setdefault(uid, []).append({"game": game, "day": day, "price": p, "date": __import__('datetime').datetime.now().strftime("%d %b %Y")})
    save_data(); del pending_buy[uid]
    vip_list = globals().get("vip_users", globals().get("VIP_USERS", globals().get("vip_list", [])))
    vip_text = "👑 Vip pricing" if uid in vip_list else "Normal pricing"
    bot.send_message(c.message.chat.id,f"✅ Purchase Successful!\n\n🎯 Game: {game}\n⏰ Duration: {day.replace('D',' Days')} \n💰 Paid: ₹{p} ({vip_text})\n💰 Remaining Balance: ₹{user_balance[uid]}\n\n🔑 Your Key:\n<code>{key}</code>\n\n💡 Use My Purchases to view history!",parse_mode="HTML")
    bot.send_message(c.message.chat.id,"📋 Back to main menu:",reply_markup=main_kb(uid))
    return


    if data == "confirm_no":
        uid = str(c.from_user.id)
        pending_buy.pop(uid, None)
        try:
            bot.answer_callback_query(c.id, "Cancelled")
        except:
            pass
        try:
            bot.edit_message_text("❌ Cancelled. Kono taka katlo na.", c.message.chat.id, c.message.message_id)
        except:
            pass
        return
        

@bot.message_handler(func=lambda m: m.text and "Add Stock" in m.text)
def add_stock_btn(m):
    if m.from_user.id==ADMIN_ID: bot.send_message(m.chat.id,"👇 Select",reply_markup=add_stock_inline_kb())
@bot.message_handler(func=lambda m: m.text and "Delete Stock" in m.text)
def del_stock_btn(m):
    if m.from_user.id==ADMIN_ID: pending_admin[str(m.from_user.id)]="del_stock"; bot.send_message(m.chat.id,"Format: CARROM 1D")
@bot.message_handler(func=lambda m: m.text and "Add Balance" in m.text)
def add_bal_btn(m):
    if m.from_user.id==ADMIN_ID:bot.send_message(m.chat.id,"Enter USER ID:");pending_admin[str(m.from_user.id)]="add_bal";
@bot.message_handler(func=lambda m: m.text and "Set Price" in m.text)
def set_price_btn(m):
    if m.from_user.id==ADMIN_ID: pending_admin[str(m.from_user.id)]="set_price"; bot.send_message(m.chat.id,f"Current {price}")
@bot.message_handler(func=lambda m: m.text and "Broadcast" in m.text)
def broadcast_btn(m):
    if m.from_user.id==ADMIN_ID: pending_admin[str(m.from_user.id)]="broadcast"; bot.send_message(m.chat.id,"Broadcast msg")
@bot.message_handler(func=lambda m: m.text and "Make VIP" in m.text and "Cancel" not in m.text)
def make_vip_btn(m):
    if m.from_user.id==ADMIN_ID: pending_admin[str(m.from_user.id)]="make_vip"; bot.send_message(m.chat.id,"VIP UserID")
@bot.message_handler(func=lambda m: m.text and "Make Reseller" in m.text)
def make_res_btn(m):
    if m.from_user.id==ADMIN_ID: pending_admin[str(m.from_user.id)]="make_reseller"; bot.send_message(m.chat.id,"Reseller UserID")
@bot.message_handler(func=lambda m: m.text and "Cancel VIP" in m.text)
def cancel_vip_btn(m):
    if m.from_user.id==ADMIN_ID: pending_admin[str(m.from_user.id)]="cancel_vip"; bot.send_message(m.chat.id,"Cancel VIP UserID")
@bot.message_handler(func=lambda m: m.text and "Cancel Reseller" in m.text)
def cancel_res_btn(m):
    if m.from_user.id==ADMIN_ID: pending_admin[str(m.from_user.id)]="cancel_reseller"; bot.send_message(m.chat.id,"Cancel Reseller UserID")
@bot.message_handler(func=lambda m: m.text and "Balance" in m.text)
def balance_handler(m):
    uid=str(m.from_user.id)
    bal=user_balance.get(uid,0)
    plan=user_plan.get(uid,"Normal")
    ptxt="VIP 👑 VIP/Reseller" if str(plan).lower() in ["vip","reseller"] else "Normal"
    extra="\n👑 VIP Pricing Active - You get exclusive reseller rates!" if "Reseller" in ptxt else ""
    bot.send_message(m.chat.id,f"💰 Your Wallet\n\n💰 Current Balance: ₹{bal}\n👑 Current Plan: {ptxt}{extra}\n\n🚀 Top up via ➕ Add Funds to purchase premium keys!",reply_markup=main_kb(uid))
@bot.message_handler(func=lambda m: m.text and "Stock" in m.text)
def stock_handler(m): bot.send_message(m.chat.id,get_stock_text(),reply_markup=main_kb(str(m.from_user.id)))
@bot.message_handler(func=lambda m: m.text and "Stats" in m.text)
def stats_handler(m):
    if m.from_user.id==ADMIN_ID: bot.send_message(m.chat.id,f"Users {len(user_balance)}",reply_markup=admin_kb())
@bot.message_handler(func=lambda m: m.text and "Buy 1 Days" in m.text)
def buy1(m): bot.send_message(m.chat.id,"🎁 1 Days - Select Game",reply_markup=buy_game_kb("1D"))
@bot.message_handler(func=lambda m: m.text and "Buy 3 Days" in m.text)
def buy3(m): bot.send_message(m.chat.id,"🎁 3 Days - Select Game",reply_markup=buy_game_kb("3D"))
@bot.message_handler(func=lambda m: m.text and "Buy 7 Days" in m.text)
def buy7(m): bot.send_message(m.chat.id,"🎁 7 Days - Select Game",reply_markup=buy_game_kb("7D"))
@bot.message_handler(func=lambda m: m.text and "Buy 15 Days" in m.text)
def buy15(m): bot.send_message(m.chat.id,"🎁 15 Days - Select Game",reply_markup=buy_game_kb("15D"))
@bot.message_handler(func=lambda m: m.text and "Buy 30 Days" in m.text)
def buy30(m): bot.send_message(m.chat.id,"🎁 30 Days - Select Game",reply_markup=buy_game_kb("30D"))
@bot.message_handler(func=lambda m: m.text and "Add Funds" in m.text)
def add_funds_cmd(m):
    uid=str(m.from_user.id); pending_funds[uid]="amount"
    bot.send_message(m.chat.id,"💰 Add Funds\n\nKitna rupees add karoge? Amount likho (jaise: 100",reply_markup=telebot.types.ReplyKeyboardMarkup(resize_keyboard=True).add(telebot.types.KeyboardButton("❌ Cancel")))
    
@bot.message_handler(func=lambda m: str(m.from_user.id) in pending_funds and pending_funds[str(m.from_user.id)]=="amount")
def funds_amount_handler(m):
    uid=str(m.from_user.id)
    if "cancel" in m.text.strip().lower():
            pending_funds.pop(uid,None); bot.send_message(m.chat.id,"❌ Cancel ho gaya",reply_markup=main_kb(uid)); return 
    try:
        amt=int(m.text.strip())
    except: bot.send_message(m.chat.id, "❌ Sirf number likho, jaise: 100",reply_markup=main_kb(uid)); return
    if amt<5: bot.send_message(m.chat.id, "❌ Minimum 5 rupees.",reply_markup=main_kb(uid)); return
    pending_funds[uid]=amt; pending_utr[uid]=amt
    upi_link=f"upi://pay?pa={UPI_ID}&pn={UPI_NAME}&am={amt}&cu=INR"
    qr_url=f"https://api.qrserver.com/v1/create-qr-code/?size=400x400&margin=120&data={upi_link}"
    qr_img=Image.open(io.BytesIO(requests.get(qr_url).content)).convert("RGB"); new_img=Image.new("RGB",(500,500),"white"); new_img.paste(qr_img,(50,20)); draw=ImageDraw.Draw(new_img); draw.text((150,440),"SCAN TO PAY",fill="black"); bio=io.BytesIO(); bio.name="qr.png"; new_img.save(bio,"PNG"); bio.seek(0)
    markup2 = types.InlineKeyboardMarkup()
    markup2.add(types.InlineKeyboardButton(f"✅ Maine Pay Kar Diya - {amt} Rs", callback_data=f"pay_done:{amt}"))
    markup2.add(types.InlineKeyboardButton("❌ Cancel", callback_data="cancel_funds"))
    bot.send_message(m.chat.id, "QR aa gaya", reply_markup=types.ReplyKeyboardRemove())
    bot.send_photo(m.chat.id, bio, caption=f"💳 {amt} Rupees Pay Kro\n\nUPI ID: {UPI_ID}\nName: {UPI_NAME}\n\n1. PhonePe / GPay se QR scan karke {amt} rupees bhejo\n2. Pay karne ke baad niche wala button dabao", reply_markup=markup2)

@bot.callback_query_handler(func=lambda c: c.data.startswith("pay_done:"))
def pay_done_handler(c):
    amt = c.data.split(":")[1]
    uid = c.from_user.id
    if c.from_user.id != uid:
        bot.answer_callback_query(c.id, "Ye tumhara payment nahi hai!", show_alert=True)
        return
    try:
        bot.delete_message(c.message.chat.id, c.message.message_id)
        bot.delete_message(c.message.chat.id, c.message.message_id - 1)
    except:
        try:
            bot.edit_message_reply_markup(c.message.chat.id, c.message.message_id, reply_markup=None)
        except:
            pass
    bot.send_message(c.message.chat.id, "✅ Payment Received!\n⏳ Auto Verification chal raha hai...\n💰 1-2 minute me balance auto add ho jayega.", reply_markup=main_kb(str(uid)))
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("✅ HAAN - Approve", callback_data=f"pay_ok:{uid}:{amt}:NO_UTR"), types.InlineKeyboardButton("❌ NAHI - Reject", callback_data=f"pay_no:{uid}:NO_UTR"))
    bot.send_message(ADMIN_ID, f"💰 Naya Payment Aaya Hai\n\nUser: {uid}\nAmount: {amt} Rs\n\nKya aapko {amt} Rs mil gaya hai?\nPhonePe / GPay me check karo\n\nApprove karoge?", reply_markup=markup)
@bot.message_handler(func=lambda m: m.text and m.text.startswith("/cancel"))
def cancel_cmd(m):
    if str(m.from_user.id) != str(ADMIN_ID): return
    try:
        uid=m.text.split()[1]
        user_plan[uid]="FREE"; save_data()
        bot.send_message(int(uid), "❌ Tumhara VIP / Reseller cancel ho gaya hai! 😔\nDobara lena ho to admin se baat karo.")
        bot.send_message(m.chat.id, f"{uid} FREE")
    except:
        bot.send_message(m.chat.id, "Use: /cancel USERID")
        
@bot.message_handler(func=lambda m: str(m.from_user.id) in pending_admin or "Back to Main" in (m.text or ""))
def pending_admin_handler(m):
    uid=str(m.from_user.id); task=pending_admin.get(uid); txt=m.text or ""
    if any(x in txt for x in ["Add Stock","Delete Stock","Make VIP","Reseller","Cancel","Back to Main","Buy","Balance","Add Funds","/start","/admin","Stock","Add Balance","Broadcast","Set Price","Stats"]): pending_admin.pop(uid, None); bot.send_message(m.chat.id, "Main Menu", reply_markup=main_kb(uid)); return
    try:
        if task=="add_bal":
            parts=txt.split()
            if len(parts)==1:
                pending_admin[uid]=f"add_bal_amt:{parts[0]}"; bot.send_message(m.chat.id,f"UserID: {parts[0]}\nAb Amount bhejo - kitna add karna hai?"); return
            target=parts[0]; amt=float(parts[1]); user_balance[target]=user_balance.get(target,0)+amt; save_data(); bot.send_message(m.chat.id,f"Added Rs.{amt} to {target}")
        elif task.startswith("add_bal_amt:"):
            target=task.split(":")[1]; amt=float(txt.strip()); user_balance[target]=user_balance.get(target,0)+amt; save_data(); pending_admin.pop(uid,None); bot.send_message(m.chat.id,f"✅ Added Rs.{amt} to {target}\nNew Balance: Rs.{user_balance[target]}")
        elif task=="set_price":
            parts=txt.split(); day=parts[0].upper(); p=int(parts[1]); price[day]=p; save_data(); bot.send_message(m.chat.id,f"Price {day} = Rs.{p}")
        elif task=="broadcast":
            c=0
            for u in user_balance.keys():
                try: bot.send_message(int(u),txt); c+=1
                except: pass
            bot.send_message(m.chat.id,f"Broadcast {c}")
        elif task=="make_vip" and int(txt.strip()) in vip_users: bot.send_message(m.chat.id, "Ye pehle se VIP hai!"); pending_admin.pop(str(m.chat.id), None)
        elif task=="make_vip": uid=txt.strip(); user_plan[uid]="VIP"; vip_users.add(int(uid)); vip_expiry[uid]=9999999999; vip_sales[uid]=0; save_data(); bot.send_message(int(uid), "🎉 Welcome to VIP Reseller! Jab tak tum cancel nahi karoge tab tak VIP rahega. 3000+ sell karne par Top 3 Bonus milega."); bot.send_message(m.chat.id, f"✅ {uid} ko VIP bana diya gaya, jab tak tum cancel nahi karoge tab tak rahega")
        elif task=="make_reseller": user_plan[txt.strip()]="RESELLER"; save_data(); bot.send_message(m.chat.id,f"{txt} RESELLER")
        elif (task=="cancel_vip" or task=="cancel_reseller") and user_plan.get(txt.strip(), "FREE")=="FREE": bot.send_message(m.chat.id, "Ye pehle se FREE hai!"); pending_admin.pop(str(m.chat.id), None)
        elif task=="cancel_vip" or task=="cancel_reseller": uid=txt.strip(); user_plan[uid]="FREE"; vip_users.discard(int(uid)); save_data(); bot.send_message(int(uid), "❌ Tumhara VIP / Reseller cancel ho gaya hai! 😔\nDobara lena ho to admin se baat karo."); bot.send_message(m.chat.id, f"{uid} FREE")
        elif task=="del_stock":
            t=txt.upper()
            for d in ["1D","3D","7D","15D","30D"]:
                if d in t:
                    if "CARROM" in t: stock_carrom[d]=[]; save_data(); bot.send_message(m.chat.id,f"CARROM {d} Cleared")
                    if "BALL" in t or "8" in t: stock_8ball[d]=[]; save_data(); bot.send_message(m.chat.id,f"8BALL {d} Cleared")
        pending_admin.pop(uid,None)
    except Exception as e:                          bot.send_message(m.chat.id, f"Error: {e}")
@bot.callback_query_handler(func=lambda c: c.data.startswith("pay_"))
def payment_approval(c):
    if c.from_user.id != ADMIN_ID:
        return
    try:
        parts = c.data.split(":")
        action = parts[0]
        target_uid = parts[1]
        if action == "pay_ok":
            amt = float(parts[2])
            utr = parts[3]
            user_balance[target_uid] = user_balance.get(target_uid, 0) + amt
            save_data()
            used_utrs.add(utr)
            save_data()
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True).add("🚀 Buy 1 Days", "🚀 Buy 3 Days").add("🚀 Buy 7 Days", "🚀 Buy 15 Days").add("🚀 Buy 30 Days", "📦 Stock").add("➕ Add Funds", "💰 Balance").add("📁 Get Files", "📋 Purchase History")
            bot.send_message(int(target_uid), f"✅ Payment Approved!\nRs.{amt} balance add ho gaya hai.\nAb Buy kar sakte ho.", reply_markup=main_kb(str(target_uid)))
            bot.edit_message_text(f"✅ APPROVED\nUser: {target_uid}\nAmount: {amt}\nUTR: {utr}", c.message.chat.id, c.message.message_id)
        elif action == "pay_no":
            utr = parts[2]
            markup = types.ReplyKeyboardMarkup(resize_keyboard=True).add("🚀 Buy 1 Days", "🚀 Buy 3 Days").add("🚀 Buy 7 Days", "🚀 Buy 15 Days").add("🚀 Buy 30 Days", "📦 Stock").add("➕ Add Funds", "💰 Balance").add("📁 Get Files", "📋 Purchase History")
            bot.send_message(int(target_uid), f"❌ Payment Rejected!\nUTR: {utr}\nAdmin ne reject kar diya hai. Admin se contact karo.", reply_markup=main_kb(str(target_uid)))
        bot.edit_message_text(f"❌ REJECTED\nUser: {target_uid}\nUTR: {utr}", c.message.chat.id, c.message.message_id)
        bot.answer_callback_query(c.id)
    except Exception as e:
        bot.send_message(c.message.chat.id, f"Error: {e}")
@bot.message_handler(func=lambda m: m.text == "📁 Get Files")
def handle_get_files(m):
    bot.copy_message(m.chat.id, "@gamingkoushikyt", 535)
    bot.send_message(m.chat.id, "📁 Here is your file!\nℹ️ Tap to download and install.")
    bot.send_message(m.chat.id, "📋 Back to main menu:", reply_markup=main_kb(str(m.chat.id)))
print("Bot Started...")
@bot.message_handler(func=lambda m: m.text == "📋 Purchase History")
def handle_purchase_history(m):
    uid = str(m.chat.id)
    hist = globals().get("purchase_history", {}).get(uid, [])
    if not hist:
        txt = "📋 Purchase History\n\n❌ you have no purchases yet."
    else:
        txt = f"📋 Purchase History\n\nTotal Keys: {len(hist)}\n\n"
        for i, h in enumerate(hist, 1):
            txt += f"{i}. {h.get('game','?')} - {h.get('day','?')} - {h.get('price','?')} Rs\n   📅 {h.get('date','')}\n"
    bot.send_message(m.chat.id, txt, reply_markup=main_kb(uid))
bot.polling(none_stop=True)
