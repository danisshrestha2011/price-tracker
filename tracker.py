"""
Price Tracker Bot
-----------------
Scrapes product prices from a website,
saves history to CSV, and sends email
alerts when price drops below target.

Author  : Your Name
GitHub  : github.com/yourusername
"""

import requests
import csv
import os
import smtplib
from bs4 import BeautifulSoup
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


# ── CONFIGURATION ────────────────────────────────
URL = "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"
MY_EMAIL = "kudunewar@gmail.com"
APP_PASSWORD = "xxxa rzhx bcls pbyg"  # Use an app password for Gmail
TARGET_PRICE = 55.00
CSV_FILE = "price_history.csv"
# ─────────────────────────────────────────────────


def get_price(url):
    """Scrape title and price from the given URL."""
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"❌ Failed to fetch page: {e}")
        return None

    soup = BeautifulSoup(response.text, "html.parser")
    title = soup.find("h1").text.strip()
    price = float(
        soup.find("p", class_="price_color")
        .text.strip()
        .replace("£", "")
        .replace("Â", "")
    )
    return title, price


def save_to_csv(title, price):
    """Save a price record to the CSV history file."""
    now = datetime.now()
    file_exists = os.path.exists(CSV_FILE)

    with open(CSV_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["Date", "Time", "Product", "Price (£)"])
        writer.writerow([
            now.strftime("%Y-%m-%d"),
            now.strftime("%H:%M:%S"),
            title,
            price
        ])
    print(f"💾 Saved to {CSV_FILE}")


def send_alert(title, price):
    """Send an email alert when price drops below target."""
    subject = f"🔥 Price Alert! {title} dropped to £{price}"
    body = f"""
Hi there!

Your price tracker has good news!

Product       : {title}
Current Price : £{price}
Your Target   : £{TARGET_PRICE}
You Save      : £{round(TARGET_PRICE - price, 2)}

URL: {URL}

-- Price Tracker Bot 🤖
    """
    msg = MIMEMultipart()
    msg["From"] = MY_EMAIL
    msg["To"] = MY_EMAIL
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(MY_EMAIL, APP_PASSWORD)
            server.send_message(msg)
        print("📧 Alert email sent!")
    except Exception as e:
        print(f"❌ Email error: {e}")


def show_history():
    """Print price history from CSV."""
    if not os.path.exists(CSV_FILE):
        print("No history yet.")
        return
    print("\n📊 Price History:")
    print("-" * 55)
    with open(CSV_FILE, "r") as f:
        for row in csv.reader(f):
            print(" | ".join(row))
    print("-" * 55)


def run():
    """Main function — check price, save, alert if needed."""
    print("=" * 45)
    print("  🛒  PRICE TRACKER BOT  ")
    print("=" * 45)

    result = get_price(URL)
    if not result:
        return

    title, price = result

    print(f"📦 Product : {title}")
    print(f"💰 Price   : £{price}")
    print(f"🎯 Target  : £{TARGET_PRICE}")

    save_to_csv(title, price)
    show_history()

    if price <= TARGET_PRICE:
        print("🔥 Target reached! Sending alert...")
        send_alert(title, price)
    else:
        print(f"⏳ Price needs to drop £{round(price - TARGET_PRICE, 2)} more.")

    print("\n✅ Done!")


if __name__ == "__main__":
    run()
