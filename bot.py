import os
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import pytz

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
CHAT_ID = os.getenv("CHAT_ID", "")

URL = "https://matchs.tv/chaine/canal-live/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

def get_canal_live_schedule():
    try:
        res = requests.get(URL, headers=HEADERS, timeout=15)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")

        matches = []
        for row in soup.select("a.match-item, div.match, tr"):
            text = " ".join(row.get_text(" ", strip=True).split())
            if "Canal+ Live" in text or "LIVE" in text.upper():
                matches.append(f"• {text}")

        matches = list(dict.fromkeys(matches))

        tz = pytz.timezone("Europe/Berlin")
        today = datetime.now(tz).strftime("%Y-%m-%d")

        if matches:
            body = "\n".join(matches[:25])
            message = f"📺 <b>جدول Canal+ Live (1–19) ليوم {today}</b>\n⏰ التوقيت: ألمانيا (CET)\n\n{body}"
        else:
            message = f"📺 <b>جدول Canal+ Live (1–19) ليوم {today}</b>\n\nℹ️ لا توجد مباريات مباشرة مجدولة حالياً على قنوات Canal+ Live."

        return message
    except Exception as e:
        return f"⚠️ حدث خطأ أثناء جلب جدول Canal+ Live:\n{e}"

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
