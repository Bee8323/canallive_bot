import os
import requests
from datetime import datetime
import pytz

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
CHAT_ID = os.getenv("CHAT_ID", "")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; CanalLiveBot/1.0)"
}

def get_today_matches():
    tz = pytz.timezone("Europe/Berlin")
    today_iso = datetime.now(tz).strftime("%Y-%m-%d")
    matches = []

    # الدوريات والبطولات (كرة قدم + ركبي) التي تنقلها باقة Canal+
    # الأيقونة + اسم البطولة + رقم الـ ID في TheSportsDB
    competitions = [
        # كرة القدم
        ("⚽", "الدوري الإنجليزي", "4328"),
        ("⚽", "دوري أبطال أوروبا", "4480"),
        ("⚽", "الدوري الفرنسي", "4334"),
        # الركبي (Rugby)
        ("🏉", "ركبي - Top 14 الفرنسي", "4430"),
        ("🏉", "ركبي - Pro D2 الفرنسي", "4431"),
        ("🏉", "ركبي - دوري أبطال أوروبا", "4414"),
    ]

    for icon, comp_name, comp_id in competitions:
        try:
            url = f"https://www.thesportsdb.com/api/v1/json/3/eventsday.php?d={today_iso}&l={comp_id}"
            res = requests.get(url, headers=HEADERS, timeout=15)
            res.raise_for_status()
            data = res.json()
            events = data.get("events") or []
            for ev in events:
                home = ev.get("strHomeTeam", "")
                away = ev.get("strAwayTeam", "")
                time_utc = ev.get("strTime", "")[:5]  # HH:MM
                if home and away:
                    # تحويل الوقت من UTC إلى توقيت ألمانيا (شتوي +1)
                    if time_utc and ":" in time_utc:
                        h, m = map(int, time_utc.split(":"))
                        h_cet = (h + 1) % 24
                        time_str = f"{h_cet:02d}:{m:02d}"
                    else:
                        time_str = "غير محدد"
                    matches.append(
                        f"{icon} <b>{home} × {away}</b>\n"
                        f"   🏆 {comp_name} | ⏰ {time_str} (CET)"
                    )
        except Exception:
            continue

    return today_iso, matches

def build_message():
    today_iso, matches = get_today_matches()
    header = (
        f"📺 <b>جدول المباريات اليومية لباقة Canal+ Live (1–19)</b>\n"
        f"📅 التاريخ: <b>{today_iso}</b>\n"
        f"⏰ التوقيت: ألمانيا (CET)\n"
        f"━━━━━━━━━━━━━━━━\n"
    )

    if matches:
        body = "\n\n".join(matches)
    else:
        body = "ℹ️ لا توجد مباريات كرة قدم أو ركبي مسجّلة اليوم ضمن البطولات المتابعة."

    footer = (
        f"\n━━━━━━━━━━━━━━━━\n"
        f"🔗 لتأكيد رقم القناة (Live 1–19):\n"
        f"https://www.canalplus.com/live-tv/programme-tv/"
    )
    return header + body + footer

def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }
    requests.post(url, json=payload, timeout=15)

if __name__ == "__main__":
    msg = build_message()
    send_telegram_message(msg)
