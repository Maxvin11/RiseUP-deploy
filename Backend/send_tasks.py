import os
import sys
import time
import requests

import django
from django.utils import timezone
from datetime import timedelta

# ============================================
# 1) PATHLAR VA BOT TOKENNI ULASH
# ============================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# RISEUP/
#   Backend/       ← bu fayl shu yerda
#   RiseUp bot/    ← bot shu yerda
BOT_FOLDER = os.path.normpath(os.path.join(BASE_DIR, "..", "RiseUp bot"))
sys.path.append(BOT_FOLDER)

# Bot tokeni config.py ichida: TOKEN = "12345:AAAA..."
from config import TOKEN as BOT_TOKEN  # config.py ichida TOKEN bo‘lishi shart

# ============================================
# 2) DJANGO SETUP
# ============================================

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "riseup.settings")
django.setup()

from core.models import Task  # app nomi core


# ============================================
# 3) YORDAMCHI FUNKSIYALAR
# ============================================

def format_datetime(dt):
    """
    datetime obyektni chiroyli formatga o'tkazamiz.
    """
    if not dt:
        return "—"

    if timezone.is_naive(dt):
        dt = timezone.make_aware(dt, timezone.get_current_timezone())

    local_dt = timezone.localtime(dt)
    return local_dt.strftime("%d.%m.%Y • %H:%M")


def send_task_to_telegram(task: Task) -> bool:
    """
    Bitta taskni o'z egasining Telegram'iga yuboradi.
    """
    if not BOT_TOKEN:
        print("❌ BOT_TOKEN topilmadi. config.py ni tekshiring.")
        return False

    profile = getattr(task.user, "profile", None)
    if not profile or not profile.telegram_id:
        print(f"⚠️ Task #{task.id} userida telegram_id yo'q.")
        return False

    chat_id = profile.telegram_id

    type_map = {
        "short": "Qisqa javob",
        "mcq": "Ko‘p tanlov",
        "checkbox": "Checkbox",
    }

    lines = []
    lines.append("🌸 *Rejalashtirilgan savol vaqti keldi!*")
    lines.append("")
    lines.append(f"🆔 *Task #{task.id}*")
    lines.append(f"❓ *Savol:* {task.title}")
    lines.append(f"🔁 *Turi:* {type_map.get(task.type, task.type)}")

    if task.category:
        lines.append(f"🏷 *Kategoriya:* {task.category}")

    if task.scheduled_time:
        lines.append(f"📅 *Vaqti:* {format_datetime(task.scheduled_time)}")

    lines.append("")

    if task.type == "short":
        lines.append("✍️ Javobingizni *shu xabarga reply qilib* matn ko‘rinishida yozib yuboring.")
    else:
        options = list(task.options.all())
        if options:
            lines.append("📌 *Variantlar:*")
            for i, opt in enumerate(options, start=1):
                lines.append(f"{i}) {opt.text}")
        else:
            lines.append("⚠️ Bu savol uchun variantlar topilmadi.")
        lines.append("")
        lines.append("✍️ Javobingizni *shu xabarga reply qilib* yozing (masalan: `1` yoki `Backend`).")

    lines.append("")
    lines.append("ℹ️ Barcha tasklaringizni ko‘rish uchun /task buyrug‘idan foydalanishingiz mumkin.")

    text = "\n".join(lines)

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "Markdown",
    }

    try:
        resp = requests.post(url, json=payload, timeout=10)
    except Exception as e:
        print(f"❌ Task #{task.id} yuborishda xatolik: {e}")
        return False

    if resp.status_code == 200:
        print(f"✅ Task #{task.id} {chat_id} ga yuborildi.")
        return True
    else:
        print(f"❌ Task #{task.id} yuborilmadi. Telegram javobi:", resp.text)
        return False


# ============================================
# 4) ASOSIY LOOP – ANIQLIK UCHUN VAQT OYNASI
# ============================================

# Necha daqiqa ichida rejalashtirilgan tasklar "o‘z vaqtida" deb hisoblanadi
WINDOW_MINUTES = 2   # 2 daqiqa oynasi: [now - 2m, now]


def main_loop():
    print("🚀 send_tasks.py ishga tushdi. Har 60 sekundda tekshiradi...")

    try:
        while True:
            now = timezone.now()
            print("\n======================")
            print("🕒 Hozirgi vaqt (server):", format_datetime(now))

            # faqat oxirgi WINDOW_MINUTES daqiqa ichida rejalashtirilganlar
            window_start = now - timedelta(minutes=WINDOW_MINUTES)

            tasks = (
                Task.objects.filter(
                    scheduled_time__isnull=False,
                    scheduled_time__gt=window_start,   # juda eski bo‘lmasin
                    scheduled_time__lte=now,           # vaqti allaqachon yetgan
                    sent_to_telegram=False,
                    user__profile__telegram_id__isnull=False,
                )
                .select_related("user", "user__profile")
                .prefetch_related("options")
            )

            if tasks.exists():
                print(f"⏰ Oxirgi {WINDOW_MINUTES} daqiqaga mos {tasks.count()} ta task topildi:")
                for t in tasks:
                    print(f"   - #{t.id} | scheduled_time = {format_datetime(t.scheduled_time)}")
            else:
                print(f"🔎 Oxirgi {WINDOW_MINUTES} daqiqa ichida yuboriladigan task topilmadi.")

            for task in tasks:
                ok = send_task_to_telegram(task)
                if ok:
                    task.sent_to_telegram = True
                    task.save(update_fields=["sent_to_telegram"])

            # 60 sekund uxlaymiz
            time.sleep(60)

    except KeyboardInterrupt:
        print("\n🛑 Skript to‘xtatildi (Ctrl+C).")


if __name__ == "__main__":
    main_loop()
