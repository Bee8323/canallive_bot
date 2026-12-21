import os
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import pytz

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
CHAT_ID = os.getenv("CHAT_ID", "")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

SOURCES = [
    ("Canal+ Live TV", "https://www.canalplus.com/live-tv/programme-tv/"),
    ("TV-Programme", "https://tv-programme.com/canal-plus"),
    ("ProgrammeTVceSoir", "https://www.programmetvcesoir.fr/chaine/canal-plus"),
]

def get_canal_live_schedule():
    tz = pytz.timezone("Europe/Berlin")
    today = datetime.now(tz).strftime("%Y-%m-%d")
    matches = []
    used_source = None
    errors = []

    for name, url in SOURCES:
        try:
            res = requests.get(url, headers=HEADERS, timeout=15)
            res.raise_for_status()
            soup = BeautifulSoup(res.text, "html.parser")

            for el in soup.find_all(["a", "div", "tr", "li"]):
                text = " ".join(el.get_text(" ", strip=True).split())
                if len(text) > 15 and len(text) < 160:
                    if "Canal+ Live" in text or "CANAL+ LIVE" in text.upper() or "Direct" in text:
                        matches.append(f"• {text}")

            if matches:
                used_source = name
                break
        except Exception as e:
            errors.append(f"{name}: {e}")

    matches = list(dict.fromkeys(matches))

    if matches:
        body = "\n".join(matches[:20])
        return (
            f"📺 <b>جدول Canal+ Live (1–19) ليوم {today}</b>\n"
            f"⏰ التوقيت: ألمانيا (CET)\n"
            f"🔗 المصدر: {used_source}\n\n{body}"
        )
    elif errors:
        return (
            f"📺 <b>جدول Canal+ Live (1–19) ليوم {today}</b>\n\n"
            f"ℹ️ لم يتم العثور على مباريات مباشرة حالياً أو تعذر الوصول للمصادر.\n"
            f"المصدر الرسمي للمتابعة المباشرة:\nhttps://www.canalplus.com/live-tv/programme-tv/"
        )
    else:
        return (
            f"📺 <b>جدول Canal+ Live (1–19) ليوم {today}</b>\n\n"
            f"ℹ️ لا توجد مباريات مباشرة مجدولة حالياً على قنوات Canal+ Live."
        )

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
    schedule_msg = get_canal_live_schedule()
    send_telegram_message(schedule_msg)
