"""منطق الرد المشترك بين تيليجرام وواجهة الويب."""
from datetime import datetime
from zoneinfo import ZoneInfo

BUTTONS = ["📦 حالة طلب", "📝 شكوى", "🕘 ساعات العمل"]
MENU = "أهلًا بك في تمور القصيم 🌴\nاختر من الأزرار: حالة طلب، شكوى، ساعات العمل.\nاكتب «قائمة» في أي وقت."
# بيانات تجريبية: استبدلها بقاعدة بيانات حقيقية
ORDERS = {"1001": "قيد التجهيز 🧺", "1002": "في الطريق إليك 🚚", "1003": "تم التسليم ✅"}
states: dict[str, str] = {}
complaints: list[dict] = []


def hours() -> str:
    now = datetime.now(ZoneInfo("Asia/Riyadh"))
    day = now.weekday()  # الاثنين = 0 ... الأحد = 6
    end = 14 if day in (3, 4) else 17  # الخميس والجمعة
    is_open = 9 <= now.hour < end
    status = "🟢 نحن مفتوحون الآن." if is_open else "🔴 نحن مغلقون الآن."
    return ("🕘 ساعات العمل (توقيت السعودية):\n"
            "• السبت – الأربعاء: 9:00 صباحًا – 5:00 مساءً\n"
            "• الخميس والجمعة: 9:00 صباحًا – 2:00 ظهرًا\n\n"
            f"{status}")


def reply(user: str, text: str) -> str:
    text = text.strip()
    if text in ("/start", "/help", "/menu", "قائمة", "إلغاء"):
        states.pop(user, None)
        return MENU
    if text in BUTTONS:
        states.pop(user, None)

    state = states.get(user)
    if state == "complaint":
        states.pop(user)
        complaints.append({"user": user, "text": text})
        return f"تم استلام شكواك برقم #{len(complaints)} ✅ سنتواصل معك قريبًا."

    number = text.lstrip("#")
    if number.isdecimal():
        number = str(int(number))  # يقبل الأرقام العربية أيضًا
        if number in ORDERS:
            states.pop(user, None)
            return f"طلبك رقم {number}: {ORDERS[number]}"
        return "لم أجد طلبًا بهذا الرقم. تأكد منه وأرسله مرة أخرى، أو اكتب «قائمة»."

    if "ساعات" in text or "دوام" in text:
        return hours()
    if "شكوى" in text or "شكوي" in text:
        states[user] = "complaint"
        return "اكتب تفاصيل الشكوى في رسالة واحدة، أو «إلغاء» للرجوع."
    if "طلب" in text:
        states[user] = "order"
        return "أرسل رقم الطلب (للتجربة: 1001 أو 1002 أو 1003)."
    return "لم أفهم رسالتك.\n\n" + MENU
