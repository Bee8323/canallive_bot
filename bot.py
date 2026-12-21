import os
import requests
from datetime import datetime
import pytz

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
CHAT_ID = os.getenv("CHAT_ID", "")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Accept": "application/json",
}

# بطولات ESPN API (كرة قدم + ركبي)
LEAGUES = [
    # كرة القدم
    ("⚽", "الدوري الإنجليزي", "soccer/eng.1"),
    ("⚽", "دوري أبطال أوروبا", "soccer/uefa.champions"),
    ("⚽", "الدوري الفرنسي", "soccer/fra.1"),
    ("⚽", "الدوري الأوروبي", "soccer/uefa.europa"),
    # الركبي
    ("🏉", "ركبي - Top 14 الفرنسي", "rugby/270559"),
    ("🏉", "ركبي - Champions Cup", "rugby/271937"),
    ("🏉", "ركبي - Challenge Cup", "rugby/272073"),
    ("🏉", "ركبي - Six Nations", "rugby/180659"),
]

def get_today_matches():
    tz = pytz.timezone("Europe/Berlin")
    now_berlin = datetime.now(tz)
    today_display = now_berlin.strftime("%Y-%m-%d")
    today_espn = now_berlin.strftime("%Y%m%d")
    matches = []

    for icon, league_name, path in LEAGUES:
        try:
            url = f"https://site.api.espn.com/apis/site/v2/sports/{path}/scoreboard?dates={today_espn}"
            res = requests.get(url, headers=HEADERS, timeout=15)
            res.raise_for_status()
            data = res.json()
            events = data.get("events", [])

            for ev in events:
                name = ev.get("name", "")
                date_str = ev.get("date", "")  # مثال: 2026-12-21T20:00Z
                time_cet = "غير محدد"

                if date_str:
                    try:
                        dt_utc = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                        dt_berlin = dt_utc.astimezone(tz)
                        time_cet = dt_berlin.strftime("%H:%M")
                    except Exception:
                        pass

                if name:
                    matches.append(
                        f"{icon} <b>{name}</b>\n"
                        f"   🏆 {league_name} | ⏰ {time_cet} (CET)"
                    )
        except Exception:
            continue

    return today_display, matches

def build_message():
    today_display, matches = get_today_matches()
    header = (
        f"📺 <b>جدول المباريات اليومية لباقة Canal+ Live (1–19)</b>\n"
        f"📅 التاريخ: <b>{today_display}</b>\n"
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
