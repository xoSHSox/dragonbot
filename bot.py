import os, io, re, json, time, asyncio, logging, urllib.request
from telegram import InlineKeyboardButton as _IKB, InlineKeyboardMarkup as M
from telegram.ext import (Application, CommandHandler, CallbackQueryHandler,
                          MessageHandler, filters)

logging.basicConfig(level=logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("bot")

def B(text, data):
    return _IKB(text, callback_data=data)

TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = int(os.getenv("ADMIN_ID", "8925141426"))
DATA_DIR = os.getenv("DATA_DIR", ".")
os.makedirs(DATA_DIR, exist_ok=True)
DATA_FILE = os.path.join(DATA_DIR, "data.json")
FONT_FILE = os.path.join(DATA_DIR, "Vazirmatn.ttf")
FONT_URL = "https://raw.githubusercontent.com/rastikerdar/vazirmatn/master/fonts/ttf/Vazirmatn-Regular.ttf"
SUPPORT = "@SNPPZ"
CHANNEL = "https://t.me/+wxj2WsLdrIg0YTI0"
FAC = {"green": "🟢 جناح سبز", "black": "⚫ جناح سیاه", "neutral": "⚪ بی‌طرف"}
EMO = {"green": "🟢", "black": "⚫", "neutral": "⚪"}
REASONS = {"pv": "رفتن به پی‌وی دیگر بازیکنان", "ins": "فحاشی", "leak": "لو دادن دیتا و اطلاعات"}
LOCK_REASONS = {"1": "اسیر شده", "2": "بیهوش شده", "3": "رفته به کما", "4": "رعایت نکردن قوانین"}

W_ADMIN = "👑 ادمین عزیز، به سیزن ۴: رقص اژدهایان خوش آمدی 🐉\n\nاز پنل زیر بازی را مدیریت کن."
W_PLAYER = "🐉 به سیزن ۴: رقص اژدهایان خوش آمدی!\n\nیکی از گزینه‌ها را انتخاب کن:"
W_EVENT = "🎪 ادمین ایونت عزیز، خوش آمدی!\n\nاز اینجا ایونت‌ها را مدیریت کن."
RULES = ("📜 قوانین — تورنومنت وستروس گپ\n\n"
 "قانون اول – به هیچ وجه پیوی نرید و هر کاری دارید با نامه به همدیگه منتقل کنید.\n\n"
 "قانون دوم – کارهای بیهوده و بی‌دلیل نکنید و رول‌پلی خودتون رو بیش از حد خراب نکنید.\n\n"
 "قانون سوم – برای این سیزن که ساید‌بندی‌ها جزو مهم‌ترین چیزهای بازیه، به ساید خودتون خیانت نکنید. یهو ایگان نیاد با دیمون متحد بشه یا باهاش همکاری کنه.\n\n"
 "قانون چهارم – به شخصیت‌ها فحش‌های خیلی بد ندید، مخصوصاً به شخصیت‌های دختر که پلیر دارن؛ زشته. ممکنه بنتون کنم، جدی.\n\n"
 "قانون پنجم – فعالیت کنید، مخصوصاً شخصیت‌های مهم. اگه فعالیت نبینم نقش رو ازتون می‌گیرم و پلیر جایگزین می‌کنم؛ چون این سیزن مثل قبلی‌ها نیست که یه خاندان بدون فعالیت بتونه دووم بیاره.\n\n"
 "قانون ششم – هرگونه متاگیم ممنوعه؛ یعنی استفاده از اطلاعاتی که شخصیت شما در دنیای بازی به دست نیاورده و از بیرون بازی می‌دونید، تخلف محسوب می‌شه.\n\n"
 "قانون هفتم – در اقدامات خودتون واقع‌گرایی رو رعایت کنید. هر اقدامی باید متناسب با منابع، ثروت، قدرت نظامی و موقعیت شخصیت شما باشه.\n\n"
 "قانون هشتم – کشتن، اسیر کردن یا آسیب زدن به شخصیت‌های پلیرهای دیگه بدون هماهنگی با ادمین ممنوعه.\n\n"
 "قانون نهم – اقدامات باید زمان‌بر باشن. شما نمی‌تونید در یک راند هم ارتش چند هزار نفری تشکیل بدید، هم قلعه بسازید و هم چندین منطقه رو تصرف کنید.\n\n"
 "قانون دهم – استفاده از اژدهایان محدود به توانایی، سن، جثه و شرایط جسمانی اون‌هاست. هیچ اژدهایی شکست‌ناپذیر نیست.\n\n"
 "قانون یازدهم – تصمیمات و احکام ادمین در مسائل داوری لازم‌الاجراست؛ البته پلیرها حق دارن محترمانه درخواست بازبینی بدن.\n\n"
 "قانون دوازدهم – لو دادن هرگونه دیتا/اطلاعات از بازی درون گپ‌ها و پیش دیگران ممنوعه و مجازات اخطار یا بن در پی داره.\n\n"
 "قانون سیزدهم – تخلف از قوانین اخطار داره و در صورت رسیدن اخطارهای شما به ۳، از بازی بن می‌شید.")
INFO = ("به سیزن ۴: رقص اژدهایان خوش آمدید 🐉\n\n"
 "این یک بازی رول‌پلی از دوره رقص اژدهایان، از کتاب نغمه یخ و آتش نوشته جورج آر. آر. مارتین است.\n"
 "در این بازی می‌توانید خاندان و شخصیت خود را کنترل کنید،\n"
 "اقتصاد خود را تغییر دهید،\nارتش جمع کنید،\nبجنگید،\nخیانت کنید،\nاتحاد تشکیل بدهید،\n"
 "دوئل کنید،\nو با دیگر شخصیت‌ها تعامل ایجاد کنید.\n\nموفق باشید!")

DEFAULT = [
 ("ایگان دوم تارگرین","شاه هفت اقلیم و مدعی تاج و تخت","green","پسر ارشد شاه ویسریس و آلیسنت هایتاور؛ مدعی تاج و تخت آهنین به پشتیبانی جناح سبز."),
 ("آلیسنت هایتاور","ملکه وستروس","green","دختر اتو هایتاور و همسر دوم شاه ویسریس؛ مغز سیاسی جناح سبز."),
 ("ایموند تارگرین","شاهزاده و نایب‌السلطنه","green","سوارکار اژدهای ویگار و نایب‌السلطنه؛ شاهزاده‌ای جنگجو و بی‌باک."),
 ("دیرون تارگرین","شاهزاده تارگرین","green","کوچک‌ترین پسر ویسریس و آلیسنت؛ شاهزاده‌ای جوان از جناح سبز."),
 ("اتو هایتاور","دست سابق پادشاه","green","پدر ملکه آلیسنت و معمار اصلی نقشه‌های جناح سبز."),
 ("کریستون کول","لرد فرمانده گارد شاهی","green","شوالیه‌ای سرسخت و فرمانده گارد شاهی؛ وفادار به ایگان."),
 ("اورموند هایتاور","لرد هایتاور و فرمانده سپاه","green","لرد خاندان هایتاور و فرمانده سپاه جناح سبز."),
 ("تایلند لنیستر","استاد کشتی‌ها","green","برادر دوقلوی جیسون لنیستر و استاد کشتی‌های شورای شاه."),
 ("جیسون لنیستر","لرد کسترلی راک","green","لرد کسترلی راک؛ از حامیان قدرتمند جناح سبز."),
 ("لاریس استرانگ","استاد نجواگران","green","استاد نجواگران؛ مردی که اسرار دربار را می‌داند."),
 ("گوین هایتاور","شوالیه خاندان هایتاور","green","شوالیه و جنگجوی خاندان هایتاور."),
 ("هلینا تارگرین","شاهدخت تارگرین","green","شاهدخت تارگرین؛ خواهر ایگان و صاحب رؤیاهای مرموز."),
 ("رینیرا تارگرین","مدعی تاج و تخت","black","دختر ارشد شاه ویسریس و وارث نامزدشده او؛ مدعی تاج و تخت آهنین."),
 ("دیمون تارگرین","شاهزاده و همسر رینیرا","black","برادر شاه ویسریس، سوارکار کاراکسس و همسر رینیرا."),
 ("جیسریس ولاریون","ولیعهد رینیرا","black","پسر ارشد رینیرا و ولیعهد او."),
 ("لوک ولاریون","شاهزاده تارگرین","black","پسر رینیرا؛ شاهزاده‌ای جوان از جناح سیاه."),
 ("رینیس تارگرین","ملکه‌ای که هرگز نبود","black","سوارکار اژدهای ملیس؛ مشهور به «ملکه‌ای که هرگز نبود»."),
 ("کورلیس ولاریون","مار دریا و لرد دریفت‌مارک","black","مار دریا؛ پرنفوذترین دریانورد و لرد دریفت‌مارک."),
 ("کرگان استارک","لرد وینترفل","black","لرد وینترفل و فرمانروای شمال؛ از متحدان جناح سیاه."),
 ("رودریک داستین","لرد باروتون","black","لرد باروتون؛ از بنرمن‌های شمال و هوادار رینیرا."),
 ("دالتون گریجوی","لرد جزایر آهنین","black","لرد جزایر آهنین و صاحب ناوگان‌های آهنین‌زاده."),
 ("جین آرین","بانوی دره","black","بانوی دره آرین و متحد رینیرا."),
 ("اسکار تالی","شوالیه خاندان تالی","black","شوالیه خاندان تالی و از هواداران جناح سیاه."),
 ("بن‌جیکات بلک‌وود","لرد ریون‌تری هال","black","لرد ریون‌تری هال؛ جنگجویی سرسخت و رقیب دیرینه برکن‌ها."),
 ("بوروس باراتئون","لرد استورمز اِند","neutral","لرد استورمز اِند و فرمانروای سرزمین‌های طوفان؛ هنوز طرفی نگرفته."),
 ("قورن مارتل","شاهزاده دورن و لرد سان‌اسپیر","neutral","شاهزاده دورن و لرد سان‌اسپیر؛ حاکم صحراهای جنوب."),
]

D = {}

def save():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(D, f, ensure_ascii=False, indent=1)

def addchar(name, title, fac, bio, photo=None, npc=False):
    D["n"] += 1
    c = {"id": D["n"], "name": name, "title": title, "fac": fac, "bio": bio,
         "photo": photo, "player": None, "npc": npc}
    D["chars"].append(c)
    return c

def init():
    global D
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, encoding="utf-8") as f:
            D = json.load(f)
    elif os.path.exists("seed.json"):
        with open("seed.json", encoding="utf-8") as f:
            D = json.load(f)
    else:
        D = {"admin_id": OWNER_ID, "chars": [], "players": {}, "pending": {}, "n": 0}
        for n, t, f, b in DEFAULT:
            addchar(n, t, f, b)
        addchar("ویسریس تارگرین", "شاه (فقط گیرنده نامه)", "neutral",
                "شاه فعلی وستروس؛ فقط می‌توان به او نامه فرستاد.", npc=True)
    D.setdefault("locks", {})
    D.setdefault("events", {})
    D.setdefault("event_admin", None)
    save()

def getp(uid):
    return D["players"].setdefault(str(uid), {"name": "", "username": "", "warns": 0, "banned": False, "log": []})

def reg(u):
    p = getp(u.id)
    p["name"] = u.full_name
    p["username"] = u.username or ""
    save()

def is_admin(uid): return uid == D["admin_id"]
def is_banned(uid): return (not is_admin(uid)) and getp(uid)["banned"]
def can_event(uid): return is_admin(uid) or (D.get("event_admin") is not None and D.get("event_admin") == uid)
def ev_target(): return D.get("event_admin") or D["admin_id"]
def evchars(): return [c for c in D["chars"] if not c["npc"]]

def char(cid):
    try: cid = int(cid)
    except Exception: return None
    for c in D["chars"]:
        if c["id"] == cid: return c

def player_char(uid):
    for c in D["chars"]:
        if c["player"] == uid: return c

def label(uid):
    p = D["players"].get(str(uid), {})
    if p.get("username"): return "@" + p["username"]
    return p.get("name") or str(uid)

def newkey():
    D["n"] += 1
    return str(D["n"])

def num(t):
    return t.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")).strip()

def profile(c):
    t = f"{FAC[c['fac']]}\n\n{c['name']}"
    if c["title"]: t += f"\n{c['title']}"
    return t + f"\n\n{c['bio'] or ''}"

def lock_info(uid):
    l = D["locks"].get(str(uid))
    if l and l["until"] and time.time() >= l["until"]:
        D["locks"].pop(str(uid), None)
        save()
        return None
    return l

def fmt_dur(l):
    if not l["until"]: return "تا زمانی که ادمین قفل را بردارد"
    rem = max(0, l["until"] - time.time()) / 3600
    if rem >= 1: return f"{rem:.1f} ساعت دیگر"
    return f"{int(rem * 60)} دقیقه دیگر"

def lock_alert(l):
    return f"🔒 شخصیت شما قفل است.\nعلت: {l['reason']}\nمدت: {fmt_dur(l)}"

def event_text(e):
    names = "\n".join("• " + char(c)["name"] for c in e["chars"] if char(c))
    acts = "\n".join(f"{i + 1}. {x}" for i, x in enumerate(e["actions"]))
    return f"🎪 ایونت: {e['name']}\n\n{e['desc']}\n\n👥 درگیرها:\n{names}\n\n🎯 اقدام‌های قابل انجام:\n{acts or '—'}"

BACK = M([[B("🔙 بازگشت", "home")]])

def player_menu():
    return M([[B("🎭 انتخاب شخصیت", "pick")],
              [B("💬 صحبت با ادمین و پشتیبانی", "sup")],
              [B("📖 توضیحات بازی", "info")],
              [B("📣 بیانیه", "stmt"), B("✉️ نامه", "let")],
              [B("📜 قوانین", "rules"), B("📢 کانال", "chan")]])

def admin_menu():
    return M([[B("➕ افزودن شخصیت", "ac")],
              [B("👥 مدیریت شخصیت‌ها (خالی/پر/عکس/بیو)", "cm")],
              [B("📋 لیست اخطارها", "wl")],
              [B("⚠️ اخطار", "wn"), B("➖ کاهش اخطار", "wr")],
              [B("🔒 قفل کردن بازیکن", "lo"), B("⛓ لیست قفل‌شدگان", "ll")],
              [B("🎪 ایونت‌ها", "ev")],
              [B("🔁 انتقال ادمینی", "tr")],
              [B("👁 منوی بازیکن", "pmenu")]])

def ev_menu(uid):
    rows = [[B("➕ ساخت ایونت", "en")], [B("📂 ایونت‌ها", "el")]]
    if is_admin(uid): rows.append([B("👤 ادمین ایونت", "ea")])
    rows.append([B("🔙 بازگشت", "home")] if is_admin(uid) else [B("🎮 منوی بازیکن", "pmenu")])
    return M(rows)

async def send(bot, chat, text, kb=None, photo=None):
    if photo:
        try:
            return await bot.send_photo(chat, photo, caption=text[:1024], reply_markup=kb)
        except Exception as e:
            log.warning("photo fail %s", e)
    return await bot.send_message(chat, text, reply_markup=kb)

async def send_long(bot, chat, text, kb=None):
    parts = [text[i:i + 3900] for i in range(0, len(text), 3900)] or [""]
    for i, p in enumerate(parts):
        await bot.send_message(chat, p, reply_markup=kb if i == len(parts) - 1 else None)

async def send_event(bot, chat, e, text, kb=None):
    if e.get("photo"):
        try: await bot.send_photo(chat, e["photo"], caption="🎪 " + e["name"][:900])
        except Exception as err: log.warning("event photo fail %s", err)
    await send_long(bot, chat, text, kb)

async def tell(bot, uid, text, kb=None):
    try: await bot.send_message(uid, text, reply_markup=kb)
    except Exception as e: log.warning("tell fail %s", e)

async def clean(q):
    try: await q.message.delete()
    except Exception: pass

async def mark(q, note):
    try: await q.message.edit_text((q.message.text or "") + "\n\n" + note)
    except Exception: pass

async def show_home(bot, uid):
    if is_admin(uid):
        await bot.send_message(uid, W_ADMIN, reply_markup=admin_menu())
    elif D.get("event_admin") == uid:
        await bot.send_message(uid, W_EVENT, reply_markup=ev_menu(uid))
    else:
        await bot.send_message(uid, W_PLAYER, reply_markup=player_menu())

def ensure_font():
    if not os.path.exists(FONT_FILE):
        try: urllib.request.urlretrieve(FONT_URL, FONT_FILE)
        except Exception as e: log.warning("font download failed: %s", e)

async def render(bot, c, text):
    from PIL import Image, ImageDraw, ImageFont
    import arabic_reshaper
    from bidi.algorithm import get_display
    sh = lambda s: get_display(arabic_reshaper.reshape(s))
    f = await bot.get_file(c["photo"])
    raw = bytes(await f.download_as_bytearray())
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    W = 900
    im = im.resize((W, int(im.height * W / im.width)))
    font = ImageFont.truetype(FONT_FILE, 38)
    tmp = ImageDraw.Draw(im)
    lines, cur = [], ""
    for w in text.replace("\n", " ").split():
        t = (cur + " " + w).strip()
        if tmp.textlength(sh(t), font=font) <= W - 80: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    lh = 58
    band = 100 + len(lines) * lh
    out = Image.new("RGB", (W, im.height + band), (18, 18, 18))
    out.paste(im, (0, 0))
    d = ImageDraw.Draw(out)
    y = im.height + 20
    nm = sh(c["name"])
    d.text(((W - d.textlength(nm, font=font)) / 2, y), nm, font=font, fill=(212, 175, 55))
    y += 70
    for ln in lines:
        s = sh(ln)
        d.text(((W - d.textlength(s, font=font)) / 2, y), s, font=font, fill=(255, 255, 255))
        y += lh
    buf = io.BytesIO()
    out.save(buf, "JPEG", quality=90)
    buf.seek(0)
    buf.name = "statement.jpg"
    return buf

async def invoice(bot, adm, tuid, reason, delta):
    p = getp(tuid)
    c = player_char(tuid)
    new = max(0, min(3, p["warns"] + delta))
    key = newkey()
    D["pending"][key] = {"t": "warn", "uid": tuid, "reason": reason, "d": delta}
    save()
    title = "🧾 صورت‌حساب اخطار" if delta > 0 else "🧾 صورت‌حساب کاهش اخطار"
    text = (f"{title}\n\n[{c['name'] if c else 'بدون شخصیت'}]\n[{label(tuid)} | {tuid}]\n\n"
            f"اخطار [{new}/3]\nعلت: {reason}")
    if delta > 0 and new >= 3: text += "\n\n🚫 این اخطار منجر به بن شدن بازیکن می‌شود."
    await bot.send_message(adm, text, reply_markup=M([[B("✅ تایید", f"ap:{key}"), B("❌ لغو", f"rj:{key}")]]))

async def apply_lock(bot, adm, uid2, reason, hours):
    c = player_char(uid2)
    D["locks"][str(uid2)] = {"reason": reason,
                             "until": (time.time() + hours * 3600) if hours else None,
                             "name": c["name"] if c else str(uid2)}
    save()
    l = D["locks"][str(uid2)]
    await tell(bot, uid2, f"🔒 شخصیت «{l['name']}» قفل شد.\nعلت: {reason}\nمدت: {fmt_dur(l)}\n\n"
                          "در این مدت نمی‌توانی نامه یا بیانیه بفرستی.")
    await bot.send_message(adm, f"✅ «{l['name']}» قفل شد.\nعلت: {reason}\nمدت: {fmt_dur(l)}", reply_markup=BACK)

async def show_event(bot, uid, eid):
    e = D["events"].get(eid)
    if not e:
        return await bot.send_message(uid, "ایونت پیدا نشد.", reply_markup=M([[B("🔙", "el")]]))
    lines = []
    for cid in e["chars"]:
        c = char(cid)
        if not c: continue
        st = "✅ پاسخ داد" if str(cid) in e["resp"] else ("⏳ منتظر پاسخ" if c["player"] else "— بدون بازیکن")
        lines.append(f"{c['name']}: {st}")
    text = event_text(e) + f"\n\n📌 وضعیت: {'ارسال‌شده' if e['status'] == 'sent' else 'پیش‌نویس'}\n" + "\n".join(lines)
    rows = [[B("📤 ارسال به شخصیت‌ها" if e["status"] != "sent" else "📤 ارسال مجدد (به پاسخ‌نداده‌ها)", f"evs:{eid}")],
            [B("🗑 حذف", f"evx:{eid}")], [B("🔙 بازگشت", "el")]]
    await send_event(bot, uid, e, text, M(rows))

async def ask_nums(m):
    lst = evchars()
    txt = "👥 شخصیت‌های درگیر را با شماره بفرست (مثلاً: 1 2 5):\n\n" + "\n".join(f"{i}. {c['name']}" for i, c in enumerate(lst, 1))
    await m.reply_text(txt)

ADMIN_KEYS = {"ac", "af", "cm", "cs", "cv", "cf", "cp", "ce", "wl", "wn", "wp", "wz",
              "wr", "wu", "tr", "tk", "ap", "rj", "lo", "lp", "lr", "ld", "ll", "lu",
              "ea", "eas", "ek", "ex"}
EVENT_KEYS = {"ev", "en", "el", "evv", "evs", "evx", "evd"}

async def start(update, ctx):
    u = update.effective_user
    reg(u)
    ctx.user_data.clear()
    if is_banned(u.id):
        return await update.message.reply_text("🚫 شما از بازی بن شده‌اید.")
    await show_home(ctx.bot, u.id)

async def skip(update, ctx):
    ud, uid = ctx.user_data, update.effective_user.id
    if ud.get("st") == "ac_photo" and is_admin(uid):
        ud["photo"] = None
        ud["st"] = "ac_bio"
        await update.message.reply_text("📝 بیوگرافی شخصیت را بنویس:")
    elif ud.get("st") == "ev_photo" and can_event(uid):
        ud["photo"] = None
        ud["st"] = "ev_nums"
        await ask_nums(update.message)

async def cb(update, ctx):
    q = update.callback_query
    uid = q.from_user.id
    reg(q.from_user)
    bot, ud = ctx.bot, ctx.user_data
    a = q.data.split(":")
    k = a[0]
    if k not in ("pc", "pok", "stmt", "let"):
        await q.answer()
    if k == "noop": return
    if is_banned(uid):
        return await bot.send_message(uid, "🚫 شما از بازی بن شده‌اید.")
    if k in ADMIN_KEYS and not is_admin(uid): return
    if k in EVENT_KEYS and not can_event(uid): return

    if k == "home":
        ud.clear(); await clean(q); return await show_home(bot, uid)
    if k == "pmenu":
        await clean(q); return await bot.send_message(uid, W_PLAYER, reply_markup=player_menu())
    if k == "sup":
        await clean(q); return await bot.send_message(uid, f"برای صحبت با ادمین و پشتیبانی به این آیدی پیام بده:\n{SUPPORT}", reply_markup=BACK)
    if k == "info":
        await clean(q); return await bot.send_message(uid, INFO, reply_markup=BACK)
    if k == "rules":
        await clean(q); return await bot.send_message(uid, RULES, reply_markup=BACK)
    if k == "chan":
        await clean(q); return await bot.send_message(uid, f"📢 کانال بازی:\n{CHANNEL}", reply_markup=BACK)

    if k == "pick":
        await clean(q)
        rows = []
        for fac in ("green", "black", "neutral"):
            rows.append([B(FAC[fac], "noop")])
            for c in D["chars"]:
                if c["fac"] == fac and not c["npc"]:
                    rows.append([B(c["name"] + ("  ❌ پر شده" if c["player"] else ""), f"pc:{c['id']}")])
        rows.append([B("🔙 بازگشت", "home")])
        return await bot.send_message(uid, "🎭 شخصیت مورد نظرت را انتخاب کن:", reply_markup=M(rows))

    if k == "pc":
        c = char(a[1])
        if not c or c["player"]:
            return await q.answer("❌ این شخصیت پر شده است.", show_alert=True)
        if player_char(uid):
            return await q.answer("شما قبلاً شخصیت دارید.", show_alert=True)
        await q.answer(); await clean(q)
        return await send(bot, uid, profile(c) + "\n\nآیا این شخصیت را می‌خواهی؟",
                          M([[B("✅ تایید انتخاب", f"pok:{c['id']}")], [B("🔙 بازگشت به لیست", "pick")]]), c["photo"])

    if k == "pok":
        c = char(a[1])
        if not c or c["player"]:
            return await q.answer("❌ این شخصیت پر شده است.", show_alert=True)
        if player_char(uid):
            return await q.answer("شما قبلاً شخصیت دارید.", show_alert=True)
        for p in D["pending"].values():
            if p["t"] == "pick" and p["uid"] == uid:
                return await q.answer("درخواست قبلی شما در انتظار تایید است.", show_alert=True)
        await q.answer("✅ درخواست ارسال شد")
        key = newkey()
        D["pending"][key] = {"t": "pick", "uid": uid, "cid": c["id"]}
        save()
        await clean(q)
        await bot.send_message(uid, "⏳ درخواست شما برای ادمین ارسال شد. منتظر تایید بمان.", reply_markup=BACK)
        return await bot.send_message(D["admin_id"],
            f"🎭 درخواست شخصیت\n\nبازیکن: {label(uid)} ({uid})\nشخصیت: {c['name']}",
            reply_markup=M([[B("✅ قبول", f"ap:{key}"), B("❌ رد", f"rj:{key}")]]))

    if k == "stmt":
        if not player_char(uid):
            return await q.answer("ابتدا باید شخصیت داشته باشی.", show_alert=True)
        li = lock_info(uid)
        if li: return await q.answer(lock_alert(li), show_alert=True)
        await q.answer(); ud.clear(); ud["st"] = "stmt"; await clean(q)
        return await bot.send_message(uid, "📣 متن بیانیه‌ات را بنویس:", reply_markup=BACK)

    if k == "let":
        me = player_char(uid)
        if not me:
            return await q.answer("ابتدا باید شخصیت داشته باشی.", show_alert=True)
        li = lock_info(uid)
        if li: return await q.answer(lock_alert(li), show_alert=True)
        await q.answer(); ud.clear(); await clean(q)
        rows = [[B(("👑 " if c["npc"] else EMO[c["fac"]] + " ") + c["name"], f"lt:{c['id']}")]
                for c in D["chars"] if c["id"] != me["id"]]
        rows.append([B("🔙 بازگشت", "home")])
        return await bot.send_message(uid, "✉️ گیرنده نامه را انتخاب کن:", reply_markup=M(rows))

    if k == "lt":
        c = char(a[1])
        ud.clear(); ud["st"] = "let_text"; ud["to"] = c["id"]; await clean(q)
        return await bot.send_message(uid, f"✉️ متن نامه برای «{c['name']}» را بنویس:", reply_markup=BACK)

    if k == "lk":
        anon = a[1] == "a"
        cf, ct, text = player_char(uid), char(ud.get("to")), ud.get("text")
        await clean(q)
        li = lock_info(uid)
        if li:
            return await bot.send_message(uid, lock_alert(li), reply_markup=BACK)
        if not (cf and ct and text):
            return await bot.send_message(uid, "خطا؛ دوباره از اول تلاش کن.", reply_markup=BACK)
        body = f"📜 {ct['name']}\n\n{text}" + ("" if anon else f"\n\n— {cf['name']}")
        key = newkey()
        D["pending"][key] = {"t": "let", "uid": uid, "to": ct["id"], "body": body}
        save(); ud.clear()
        await bot.send_message(uid, "⏳ نامه‌ات برای بررسی ادمین ارسال شد.", reply_markup=BACK)
        return await bot.send_message(D["admin_id"],
            f"✉️ نامه جدید ({'ناشناس' if anon else 'عادی'})\nفرستنده: {cf['name']} — {label(uid)} ({uid})\n"
            f"گیرنده: {ct['name']}\n\n──────────\n{body}",
            reply_markup=M([[B("✅ تایید و ارسال", f"ap:{key}"), B("❌ رد", f"rj:{key}")]]))

    # ---------- ایونت (سمت بازیکن) ----------
    if k == "eva":
        e = D["events"].get(a[1]); c = player_char(uid)
        if not e or not c or c["id"] not in e["chars"]:
            return await bot.send_message(uid, "این ایونت برای شخصیت تو نیست.")
        if str(c["id"]) in e["resp"]:
            return await bot.send_message(uid, "قبلاً اقدامت را برای این ایونت ثبت کرده‌ای.")
        i = int(a[2])
        if i >= len(e["actions"]): return
        ud.clear(); ud["st"] = "ev_scn"; ud["eid"] = a[1]; ud["ai"] = i; ud["scn"] = []
        return await bot.send_message(uid,
            f"✅ اقدام انتخابی: {e['actions'][i]}\n\n✍️ حالا سناریوی اقدامت را بنویس. "
            "می‌توانی در چند پیام بنویسی (محدودیتی برای طول متن نیست). "
            "وقتی نوشتنت تمام شد، دکمه‌ی «تایید و ارسال» را بزن.", reply_markup=BACK)

    if k == "evok":
        e = D["events"].get(ud.get("eid")); c = player_char(uid); scn = ud.get("scn")
        await clean(q)
        if not (e and c and scn):
            return await bot.send_message(uid, "خطا؛ دوباره از دکمه‌های ایونت شروع کن.", reply_markup=BACK)
        if str(c["id"]) in e["resp"]:
            return await bot.send_message(uid, "قبلاً اقدامت ثبت شده.", reply_markup=BACK)
        action = e["actions"][ud["ai"]]
        full = "\n\n".join(scn)
        e["resp"][str(c["id"])] = {"uid": uid, "action": action, "scenario": full}
        save()
        head = (f"📩 اقدام در ایونت «{e['name']}»\nشخصیت: {c['name']}\nبازیکن: {label(uid)} ({uid})\n\n"
                f"🎯 اقدام: {action}\n\n📝 سناریو:\n")
        try: await send_long(bot, ev_target(), head + full)
        except Exception as err: log.warning("event resp fail %s", err)
        ud.clear()
        return await bot.send_message(uid, "✅ اقدامت ثبت و برای ادمین ارسال شد.", reply_markup=BACK)

    # ---------- تایید / رد ----------
    if k in ("ap", "rj"):
        p = D["pending"].pop(a[1], None)
        if not p: return await mark(q, "⚠️ این مورد قبلاً بررسی شده.")
        ok, t = k == "ap", p["t"]
        note = "✅ تایید شد" if ok else "❌ رد شد"
        if t == "pick":
            c = char(p["cid"])
            if ok:
                if not c or c["player"] or player_char(p["uid"]):
                    note = "⚠️ شخصیت پر شده یا بازیکن قبلاً شخصیت دارد"
                else:
                    c["player"] = p["uid"]
                    await tell(bot, p["uid"], f"✅ درخواستت تایید شد!\nاکنون تو «{c['name']}» هستی. موفق باشی 🐉")
            else:
                await tell(bot, p["uid"], f"❌ درخواست شخصیت «{c['name'] if c else ''}» رد شد. می‌توانی شخصیت دیگری انتخاب کنی.")
        elif t == "let":
            ct = char(p["to"])
            if ok:
                if ct and ct["player"] and not ct["npc"]:
                    await tell(bot, ct["player"], p["body"])
                    note = "✅ نامه برای بازیکن گیرنده ارسال شد"
                else:
                    await bot.send_message(D["admin_id"], "📬 گیرنده بازیکن ندارد (یا شخصیت راوی است)؛ نامه:\n\n" + p["body"])
                    note = "📬 گیرنده بازیکن ندارد؛ نامه دوباره برای خودت ارسال شد"
            else:
                await tell(bot, p["uid"], "❌ نامه‌ات توسط ادمین رد شد.")
        elif t == "warn":
            if not ok: note = "❌ لغو شد"
            else:
                pl, c = getp(p["uid"]), player_char(p["uid"])
                name = c["name"] if c else "-"
                if p["d"] > 0:
                    pl["warns"] = min(3, pl["warns"] + 1)
                    n = pl["warns"]
                    msg = f"پلیر شخصیت {name}\nشما به علت\n\n{p['reason']}\n\n[{n}/3] اخطار دریافت کردید"
                    if n == 2: msg += "\n\nدر صورت گرفتن اخطاری دیگر بن می‌شوید🚫"
                    if n >= 3:
                        pl["banned"] = True
                        if c: c["player"] = None
                        msg += "\n\n🚫 شما از بازی بن شدید."
                else:
                    pl["warns"] = max(0, pl["warns"] - 1)
                    n = pl["warns"]
                    if pl["banned"] and n < 3: pl["banned"] = False
                    msg = f"پلیر شخصیت {name}\nیک اخطار شما به علت\n\n{p['reason']}\n\nکم شد.\nاخطارهای فعلی: [{n}/3]"
                pl["log"].append(("+" if p["d"] > 0 else "-") + p["reason"])
                await tell(bot, p["uid"], msg)
                note = f"✅ ثبت شد؛ اخطار فعلی [{n}/3]"
        save()
        return await mark(q, note)

    # ---------- شخصیت‌ها ----------
    if k == "ac":
        ud.clear(); ud["st"] = "ac_name"; await clean(q)
        return await bot.send_message(uid, "➕ نام شخصیت جدید را بنویس:", reply_markup=BACK)
    if k == "af":
        ud["fac"] = a[1]; ud["st"] = "ac_photo"; await clean(q)
        return await bot.send_message(uid, "🖼 عکس شخصیت را بفرست (اگر نمی‌خواهی /skip بزن):")

    if k == "cm":
        ud.clear(); await clean(q)
        rows = [[B(f"{EMO[c['fac']]} {c['name']} — " + ("خالی" if not c["player"] else label(c["player"])), f"cs:{c['id']}")]
                for c in D["chars"] if not c["npc"]]
        rows.append([B("🔙 بازگشت", "home")])
        return await bot.send_message(uid, "👥 یک شخصیت را انتخاب کن:", reply_markup=M(rows))
    if k == "cs":
        c = char(a[1]); await clean(q)
        st = "خالی" if not c["player"] else f"پر ({label(c['player'])} | {c['player']})"
        rows = []
        if c["player"]: rows.append([B("🧹 خالی کردن", f"cv:{c['id']}")])
        rows.append([B("🆔 پر کردن با آیدی تلگرام", f"cf:{c['id']}")])
        rows.append([B("🖼 تغییر عکس", f"cp:{c['id']}"), B("📝 تغییر بیو", f"ce:{c['id']}")])
        rows.append([B("🔙 بازگشت", "cm")])
        return await send(bot, uid, profile(c) + f"\n\nوضعیت: {st}", M(rows), c["photo"])
    if k == "cv":
        c = char(a[1])
        if c["player"]:
            await tell(bot, c["player"], f"ℹ️ شخصیت «{c['name']}» توسط ادمین از شما گرفته شد.")
        c["player"] = None; save(); await clean(q)
        return await bot.send_message(uid, f"🧹 «{c['name']}» خالی شد.", reply_markup=BACK)
    if k == "cf":
        ud.clear(); ud["st"] = "c_fill"; ud["cid"] = int(a[1]); await clean(q)
        return await bot.send_message(uid, "🆔 آیدی عددی تلگرام بازیکن را بفرست:", reply_markup=BACK)
    if k == "cp":
        ud.clear(); ud["st"] = "c_photo"; ud["cid"] = int(a[1]); await clean(q)
        return await bot.send_message(uid, "🖼 عکس جدید را بفرست:", reply_markup=BACK)
    if k == "ce":
        ud.clear(); ud["st"] = "c_bio"; ud["cid"] = int(a[1]); await clean(q)
        return await bot.send_message(uid, "📝 بیوگرافی جدید را بنویس:", reply_markup=BACK)

    # ---------- اخطار ----------
    if k == "wl":
        await clean(q)
        lines = []
        for key, p in D["players"].items():
            if int(key) == D["admin_id"]: continue
            c = player_char(int(key))
            if c or p["warns"] or p["banned"]:
                lines.append(f"{c['name'] if c else 'بدون شخصیت'} | {label(int(key))}\nاخطار [{p['warns']}/3]" + (" 🚫 بن" if p["banned"] else ""))
        return await bot.send_message(uid, "📋 لیست اخطارها:\n\n" + ("\n\n".join(lines) if lines else "هنوز بازیکنی نیست."), reply_markup=BACK)
    if k == "wn":
        ud.clear(); await clean(q)
        rows = [[B(f"{c['name']} — {label(c['player'])}", f"wp:{c['player']}")] for c in D["chars"] if c["player"]]
        rows.append([B("🔙 بازگشت", "home")])
        return await bot.send_message(uid, "⚠️ بازیکن مورد نظر را انتخاب کن:", reply_markup=M(rows))
    if k == "wp":
        ud["wu"] = int(a[1]); await clean(q)
        return await bot.send_message(uid, "علت اخطار را انتخاب کن:", reply_markup=M([
            [B("رفتن به پی‌وی", "wz:pv")], [B("فحاشی", "wz:ins")],
            [B("لو دادن دیتا و اطلاعات", "wz:leak")], [B("✍️ دلیل دلخواه", "wz:cus")],
            [B("🔙 بازگشت", "home")]]))
    if k == "wz":
        await clean(q)
        if a[1] == "cus":
            ud["st"] = "w_cus"
            return await bot.send_message(uid, "علت اخطار را بنویس:")
        return await invoice(bot, uid, ud.get("wu"), REASONS[a[1]], +1)
    if k == "wr":
        ud.clear(); await clean(q)
        rows = []
        for key, p in D["players"].items():
            if p["warns"] > 0:
                c = player_char(int(key))
                rows.append([B(f"{c['name'] if c else label(int(key))} — [{p['warns']}/3]", f"wu:{key}")])
        rows.append([B("🔙 بازگشت", "home")])
        return await bot.send_message(uid, "➖ بازیکن مورد نظر برای کاهش اخطار:", reply_markup=M(rows))
    if k == "wu":
        ud["wu"] = int(a[1]); ud["st"] = "w_sub"; await clean(q)
        return await bot.send_message(uid, "علت کاهش اخطار را بنویس:")

    # ---------- قفل کردن ----------
    if k == "lo":
        ud.clear(); await clean(q)
        rows = [[B(("🔒 " if lock_info(c["player"]) else "") + f"{c['name']} — {label(c['player'])}", f"lp:{c['player']}")]
                for c in D["chars"] if c["player"]]
        rows.append([B("🔙 بازگشت", "home")])
        return await bot.send_message(uid, "🔒 بازیکنی که می‌خواهی قفل کنی را انتخاب کن:", reply_markup=M(rows))
    if k == "lp":
        ud["lu"] = int(a[1]); await clean(q)
        return await bot.send_message(uid, "علت قفل شدن را انتخاب کن:", reply_markup=M([
            [B("۱. اسیر شده", "lr:1")], [B("۲. بیهوش شده", "lr:2")],
            [B("۳. رفته به کما", "lr:3")], [B("۴. رعایت نکردن قوانین", "lr:4")],
            [B("🔙 لغو", "home")]]))
    if k == "lr":
        ud["lreason"] = LOCK_REASONS[a[1]]; await clean(q)
        return await bot.send_message(uid, "مدت قفل را انتخاب کن:", reply_markup=M([
            [B("♾ تا زمانی که ادمین برگرداند", "ld:inf")],
            [B("⏱ زمان‌بندی (ساعت)", "ld:t")], [B("🔙 لغو", "home")]]))
    if k == "ld":
        await clean(q)
        if a[1] == "inf":
            uid2, reason = ud.get("lu"), ud.get("lreason"); ud.clear()
            if not uid2 or not reason: return await bot.send_message(uid, "خطا؛ دوباره تلاش کن.", reply_markup=BACK)
            return await apply_lock(bot, uid, uid2, reason, None)
        ud["st"] = "lock_hours"
        return await bot.send_message(uid, "⏱ تعداد ساعت را بفرست (فقط عدد، مثلاً 6 یا 0.5):")
    if k == "ll":
        await clean(q)
        for key in list(D["locks"].keys()): lock_info(int(key))
        rows, lines = [], []
        for key, l in D["locks"].items():
            lines.append(f"🔒 {l['name']} | {label(int(key))}\nعلت: {l['reason']}\nمدت: {fmt_dur(l)}")
            rows.append([B(f"🔓 آزاد کردن {l['name']}", f"lu:{key}")])
        rows.append([B("🔙 بازگشت", "home")])
        return await bot.send_message(uid, "⛓ لیست قفل‌شدگان:\n\n" + ("\n\n".join(lines) if lines else "کسی قفل نیست."), reply_markup=M(rows))
    if k == "lu":
        l = D["locks"].pop(a[1], None); save(); await clean(q)
        if l:
            await tell(bot, int(a[1]), f"🔓 قفل شخصیت «{l['name']}» برداشته شد.")
        return await bot.send_message(uid, "🔓 قفل برداشته شد." if l else "این قفل قبلاً برداشته شده.", reply_markup=M([[B("⛓ لیست قفل‌شدگان", "ll")], [B("🔙 بازگشت", "home")]]))

    # ---------- ایونت (سمت ادمین) ----------
    if k == "ev":
        ud.clear(); await clean(q)
        return await bot.send_message(uid, "🎪 مدیریت ایونت‌ها:", reply_markup=ev_menu(uid))
    if k == "en":
        ud.clear(); ud["st"] = "ev_name"; await clean(q)
        return await bot.send_message(uid, "🎪 نام ایونت را بنویس:", reply_markup=M([[B("🔙 لغو", "ev")]]))
    if k == "el":
        await clean(q)
        rows = [[B(("📤 " if e["status"] == "sent" else "📝 ") + e["name"], f"evv:{eid}")] for eid, e in D["events"].items()]
        rows.append([B("🔙 بازگشت", "ev")])
        return await bot.send_message(uid, "📂 ایونت‌ها:" if D["events"] else "هنوز ایونتی نساخته‌ای.", reply_markup=M(rows))
    if k == "evv":
        await clean(q)
        return await show_event(bot, uid, a[1])
    if k == "evd":
        e = D["events"].get(a[1])
        if not e:
            return await bot.send_message(uid, "ایونت پیدا نشد.")
        if not e["actions"]:
            return await bot.send_message(uid, "⚠️ حداقل یک اقدام اضافه کن.")
        ud.clear(); await clean(q)
        return await show_event(bot, uid, a[1])
    if k == "evs":
        e = D["events"].get(a[1])
        if not e: return
        sent, nop, fail = [], [], []
        for cid in e["chars"]:
            c = char(cid)
            if not c or str(cid) in e["resp"]: continue
            if not c["player"]:
                nop.append(c["name"]); continue
            kb = M([[B(f"{i + 1}. {x[:40]}", f"eva:{a[1]}:{i}")] for i, x in enumerate(e["actions"])])
            try:
                await send_event(bot, c["player"], e, event_text(e) + "\n\nیکی از اقدام‌ها را با دکمه‌های زیر انتخاب کن 👇", kb)
                sent.append(c["name"])
            except Exception as err:
                log.warning("event send fail %s", err); fail.append(c["name"])
        e["status"] = "sent"; save()
        txt = "📤 ایونت ارسال شد.\n\n✅ ارسال شد: " + ("، ".join(sent) or "—")
        if nop: txt += "\n⚠️ بدون بازیکن: " + "، ".join(nop)
        if fail: txt += "\n❌ ارسال نشد (بازیکن بات را بلاک کرده یا استارت نکرده): " + "، ".join(fail)
        return await bot.send_message(uid, txt, reply_markup=M([[B("📂 ایونت‌ها", "el")], [B("🔙 بازگشت", "ev")]]))
    if k == "evx":
        D["events"].pop(a[1], None); save(); await clean(q)
        return await bot.send_message(uid, "🗑 ایونت حذف شد.", reply_markup=M([[B("📂 ایونت‌ها", "el")], [B("🔙 بازگشت", "ev")]]))

    if k == "ea":
        await clean(q)
        cur = D.get("event_admin")
        txt = "👤 ادمین ایونت فعلی: " + (f"{label(cur)} ({cur})" if cur else "ندارد")
        rows = [[B("✏️ تعیین / تغییر", "eas")]]
        if cur: rows.append([B("🗑 حذف ادمین ایونت", "ex")])
        rows.append([B("🔙 بازگشت", "ev")])
        return await bot.send_message(uid, txt, reply_markup=M(rows))
    if k == "eas":
        ud.clear(); ud["st"] = "ea_id"; await clean(q)
        return await bot.send_message(uid, "🆔 آیدی عددی تلگرام ادمین ایونت را بفرست:\n(او باید قبلاً بات را /start کرده باشد)", reply_markup=M([[B("🔙 لغو", "ev")]]))
    if k == "ek":
        new = int(a[1]); getp(new)
        D["event_admin"] = new; save(); ud.clear(); await clean(q)
        await tell(bot, new, "🎪 تو ادمین ایونت بات شدی! برای دیدن پنل /start بزن.")
        return await bot.send_message(uid, "✅ ادمین ایونت تعیین شد.", reply_markup=M([[B("🔙 بازگشت", "ev")]]))
    if k == "ex":
        old = D.get("event_admin"); D["event_admin"] = None; save(); await clean(q)
        if old: await tell(bot, old, "ℹ️ دسترسی ادمین ایونت شما برداشته شد.")
        return await bot.send_message(uid, "🗑 ادمین ایونت حذف شد.", reply_markup=M([[B("🔙 بازگشت", "ev")]]))

    # ---------- انتقال ادمینی ----------
    if k == "tr":
        ud.clear(); ud["st"] = "tr_id"; await clean(q)
        return await bot.send_message(uid, "🔁 آیدی عددی تلگرام ادمین جدید را بفرست.\n(او باید قبلاً بات را /start کرده باشد)", reply_markup=BACK)
    if k == "tk":
        new = int(a[1])
        getp(new)
        D["admin_id"] = new; save(); ud.clear(); await clean(q)
        await tell(bot, new, "👑 تو اکنون ادمین بات هستی! برای دیدن پنل /start بزن.")
        return await bot.send_message(uid, "✅ ادمینی منتقل شد. از این به بعد تو بازیکن عادی هستی. /start")

async def msg(update, ctx):
    u, m = update.effective_user, update.message
    reg(u)
    ud, bot = ctx.user_data, ctx.bot
    if is_banned(u.id):
        return await m.reply_text("🚫 شما از بازی بن شده‌اید.")
    st = ud.get("st")
    t = (m.text or "").strip()
    if not st:
        return await m.reply_text("برای باز کردن منو /start بزن.")

    if st == "stmt" and t:
        li = lock_info(u.id)
        if li:
            ud.clear(); return await m.reply_text(lock_alert(li))
        c = player_char(u.id); ud.clear()
        if not c: return
        cap = f"📣 بیانیه از «{c['name']}»\nبازیکن: {label(u.id)} ({u.id})"
        sent = False
        if c["photo"]:
            try:
                img = await render(bot, c, t)
                await bot.send_photo(D["admin_id"], img, caption=cap)
                sent = True
            except Exception as e:
                log.warning("render fail: %s", e)
        if not sent:
            await send_long(bot, D["admin_id"], cap + "\n\n" + t)
        return await m.reply_text("✅ بیانیه‌ات برای ادمین ارسال شد.", reply_markup=BACK)

    if st == "let_text" and t:
        li = lock_info(u.id)
        if li:
            ud.clear(); return await m.reply_text(lock_alert(li))
        ud["text"] = t; ud["st"] = "let_type"
        return await m.reply_text("نوع نامه را انتخاب کن:", reply_markup=M([
            [B("📜 عادی", "lk:n"), B("🕶 ناشناس", "lk:a")], [B("🔙 بازگشت", "home")]]))

    if st == "ev_scn" and t:
        ud.setdefault("scn", []).append(t)
        return await m.reply_text(f"✅ بخش {len(ud['scn'])} دریافت شد. اگه ادامه داری بنویس، وگرنه تایید را بزن.",
                                  reply_markup=M([[B("✅ تایید و ارسال", "evok")], [B("🔙 لغو", "home")]]))

    if st in ("ev_name", "ev_desc", "ev_photo", "ev_nums", "ev_act"):
        if not can_event(u.id): return
        if st == "ev_name" and t:
            ud["name"] = t; ud["st"] = "ev_desc"
            return await m.reply_text("📝 توضیحات ایونت را بنویس:")
        if st == "ev_desc" and t:
            ud["desc"] = t; ud["st"] = "ev_photo"
            return await m.reply_text("🖼 عکس ایونت را بفرست (اگر نمی‌خواهی /skip بزن):")
        if st == "ev_photo" and m.photo:
            ud["photo"] = m.photo[-1].file_id; ud["st"] = "ev_nums"
            return await ask_nums(m)
        if st == "ev_nums" and t:
            lst = evchars(); nums = []
            for x in re.findall(r"\d+", num(t)):
                i = int(x)
                if 1 <= i <= len(lst) and i not in nums: nums.append(i)
            if not nums:
                return await m.reply_text("شماره معتبری نفرستادی؛ دوباره بفرست.")
            eid = newkey()
            D["events"][eid] = {"id": eid, "name": ud["name"], "desc": ud["desc"], "photo": ud.get("photo"),
                                "chars": [lst[i - 1]["id"] for i in nums], "actions": [], "status": "draft", "resp": {}}
            save(); ud["eid"] = eid; ud["st"] = "ev_act"
            return await m.reply_text("🎯 حالا اقدام‌های قابل انتخاب را یکی‌یکی بفرست (هر پیام = یک اقدام، مثلاً: قرنطینه). وقتی تمام شد دکمه‌ی پایین را بزن.",
                                      reply_markup=M([[B("✅ تمام شد", f"evd:{eid}")]]))
        if st == "ev_act" and t:
            e = D["events"].get(ud.get("eid"))
            if not e: return
            e["actions"].append(t); save()
            lst = "\n".join(f"{i + 1}. {x}" for i, x in enumerate(e["actions"]))
            return await m.reply_text(f"➕ اضافه شد.\n\nاقدام‌ها تا الان:\n{lst}\n\nاقدام بعدی را بفرست یا «تمام شد» را بزن.",
                                      reply_markup=M([[B("✅ تمام شد", f"evd:{e['id']}")]]))
        return

    if not is_admin(u.id): return

    if st == "ac_name" and t:
        ud["name"] = t; ud["st"] = "ac_fac"
        return await m.reply_text("جناح را انتخاب کن:", reply_markup=M([
            [B(FAC["green"], "af:green")], [B(FAC["black"], "af:black")], [B(FAC["neutral"], "af:neutral")]]))
    if st == "ac_photo" and m.photo:
        ud["photo"] = m.photo[-1].file_id; ud["st"] = "ac_bio"
        return await m.reply_text("📝 بیوگرافی شخصیت را بنویس:")
    if st == "ac_bio" and t:
        c = addchar(ud["name"], "", ud["fac"], t, ud.get("photo"))
        save(); ud.clear()
        return await m.reply_text(f"✅ شخصیت «{c['name']}» اضافه شد.", reply_markup=BACK)
    if st == "c_photo" and m.photo:
        c = char(ud["cid"]); c["photo"] = m.photo[-1].file_id; save(); ud.clear()
        return await m.reply_text("✅ عکس تغییر کرد.", reply_markup=BACK)
    if st == "c_bio" and t:
        c = char(ud["cid"]); c["bio"] = t; save(); ud.clear()
        return await m.reply_text("✅ بیوگرافی تغییر کرد.", reply_markup=BACK)
    if st == "c_fill" and t:
        if not num(t).isdigit(): return await m.reply_text("فقط عدد بفرست.")
        tid = int(num(t)); c = char(ud["cid"]); ud.clear()
        old = player_char(tid)
        if old: old["player"] = None
        getp(tid)["banned"] = False
        c["player"] = tid; save()
        await tell(bot, tid, f"✅ ادمین شخصیت «{c['name']}» را به تو داد. موفق باشی 🐉")
        return await m.reply_text(f"✅ «{c['name']}» برای {tid} پر شد.", reply_markup=BACK)
    if st == "w_cus" and t:
        tuid = ud.get("wu"); ud.clear()
        return await invoice(bot, u.id, tuid, t, +1)
    if st == "w_sub" and t:
        tuid = ud.get("wu"); ud.clear()
        return await invoice(bot, u.id, tuid, t, -1)
    if st == "lock_hours" and t:
        try: h = float(num(t))
        except Exception: return await m.reply_text("فقط عدد بفرست (مثلاً 6 یا 0.5).")
        if h <= 0: return await m.reply_text("عدد باید بزرگ‌تر از صفر باشد.")
        uid2, reason = ud.get("lu"), ud.get("lreason"); ud.clear()
        if not uid2 or not reason: return await m.reply_text("خطا؛ دوباره تلاش کن.", reply_markup=BACK)
        return await apply_lock(bot, u.id, uid2, reason, h)
    if st == "ea_id" and t:
        if not num(t).isdigit(): return await m.reply_text("فقط عدد بفرست.")
        return await m.reply_text(f"آیدی {num(t)} ادمین ایونت شود؟", reply_markup=M([
            [B("✅ بله", f"ek:{num(t)}")], [B("🔙 انصراف", "ev")]]))
    if st == "tr_id" and t:
        if not num(t).isdigit(): return await m.reply_text("فقط عدد بفرست.")
        return await m.reply_text(f"مطمئنی ادمینی به {num(t)} منتقل شود؟", reply_markup=M([
            [B("✅ بله، منتقل کن", f"tk:{num(t)}")], [B("🔙 انصراف", "home")]]))

async def lock_watcher(app):
    while True:
        await asyncio.sleep(60)
        try:
            now = time.time()
            for key, l in list(D.get("locks", {}).items()):
                if l["until"] and now >= l["until"]:
                    D["locks"].pop(key, None); save()
                    await tell(app.bot, int(key), f"🔓 زمان قفل شخصیت «{l['name']}» تمام شد.")
        except Exception as e:
            log.warning("watcher: %s", e)

async def post_init(app):
    app.bot_data["watcher"] = asyncio.create_task(lock_watcher(app))

async def on_error(update, ctx):
    log.error("خطا: %s", ctx.error, exc_info=ctx.error)

def main():
    init()
    ensure_font()
    app = Application.builder().token(TOKEN).post_init(post_init).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("skip", skip))
    app.add_handler(CallbackQueryHandler(cb))
    app.add_handler(MessageHandler((filters.TEXT & ~filters.COMMAND) | filters.PHOTO, msg))
    app.add_error_handler(on_error)
    app.run_polling()

main()
