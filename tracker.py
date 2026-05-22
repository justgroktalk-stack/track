from flask import Flask, request, redirect
import requests
import csv
from datetime import datetime
import os
import smtplib
from email.mime.text import MIMEText

app = Flask(__name__)

TARGET_URL = "https://www.katiedoeswhatshedoes.com"
LOG_FILE = r"C:\Users\test\click-tracker\click_logs.csv"
EMAIL_FROM = "sadguy@katiedoeswhatshedoes.com"
EMAIL_TO = "sadguy@katiedoeswhatshedoes.com"
EMAIL_PASS = "mdoz ziiy aeay kbzz"

if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Timestamp", "Token", "IP", "Country", "City", "Region", "ISP", "Lat", "Lon"])

def send_email(subject, body):
    try:
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = EMAIL_FROM
        msg["To"] = EMAIL_TO
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_FROM, EMAIL_PASS)
            server.sendmail(EMAIL_FROM, EMAIL_TO, msg.as_string())
        print("Email sent!")
    except Exception as e:
        print(f"Email error: {e}")

@app.route("/", methods=["GET"])
def track():
    token = request.args.get("id", "none")
    ip = request.headers.get("X-Forwarded-For", request.remote_addr)
    if "," in ip:
        ip = ip.split(",")[0].strip()

    geo = {}
    try:
        geo_resp = requests.get(f"http://ip-api.com/json/{ip}", timeout=5)
        if geo_resp.status_code == 200:
            geo = geo_resp.json()
    except Exception as e:
        print(f"Geo error: {e}")

    now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    row = [
        now, token, ip,
        geo.get("country", "N/A"),
        geo.get("city", "N/A"),
        geo.get("regionName", "N/A"),
        geo.get("isp", "N/A"),
        geo.get("lat", "N/A"),
        geo.get("lon", "N/A")
    ]

    with open(LOG_FILE, "a", newline="") as f:
        csv.writer(f).writerow(row)

    body = f"""New click detected!

Time:     {now}
Token:    {token}
IP:       {ip}
Location: {geo.get('city', 'N/A')}, {geo.get('regionName', 'N/A')}
Country:  {geo.get('country', 'N/A')}
ISP:      {geo.get('isp', 'N/A')}
Lat/Lon:  {geo.get('lat', 'N/A')}, {geo.get('lon', 'N/A')}
"""
    send_email("Link clicked!", body)
    print(f"Logged: {ip} | {geo.get('city','?')}, {geo.get('country','?')}")
    return redirect(TARGET_URL, code=302)

if __name__ == "__main__":
    print("Tracker live with email alerts!")
    app.run(host="0.0.0.0", port=5000)
