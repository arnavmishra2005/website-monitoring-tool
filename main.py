import os
import requests
import time
import subprocess
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Attachment, FileContent, FileName, FileType, Disposition
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import base64
import sys
import contextlib

print("\n🔐 SendGrid Configuration Required")
print("Please provide your SendGrid API Key and verified sender email.")
print("Note: Default credentials have been removed for security reasons.\n")

SENDGRID_API_KEY = input("Enter your SendGrid API Key: ").strip()
EMAIL_SENDER = input("Enter your verified sender email: ").strip()

if not SENDGRID_API_KEY or not EMAIL_SENDER:
    print("❌ Both API Key and sender email are required. Exiting.")
    sys.exit(1)

print("✅ Using provided SendGrid credentials.\n")

SCREENSHOT_FOLDER = os.path.join(os.getcwd(), 'Screenshots')
if not os.path.exists(SCREENSHOT_FOLDER):
    os.makedirs(SCREENSHOT_FOLDER)

down_sites = []

def check_website(site):
    print(f"\n🔍 Checking {site}...")
    try:
        response = requests.get(site, timeout=10)
        if response.status_code == 200:
            print(f"✅ {site} is UP. Taking screenshot for logs...")
            take_screenshot(site)
            return True
        else:
            print(f"⚠️ {site} returned status code {response.status_code}.")
            return False
    except Exception as e:
        print(f"⚠️ {site} is DOWN. Reason: {e}")
        return str(e)

def ping_website(site):
    print(f"⚠️ {site} is DOWN. Trying to ping...")
    domain = site.split("//")[-1].split("/")[0]
    try:
        output = subprocess.check_output(["ping", "-n", "3", domain], universal_newlines=True)
        if "TTL=" in output:
            print(f"✅ Ping to {domain} successful.")
            return True
        else:
            print("⏳ Ping failed.")
            return False
    except Exception:
        print("⏳ Ping failed.")
        return False

def take_screenshot(site, fallback=None):
    domain_clean = site.split("//")[-1].split("/")[0].replace(".", "_").replace(";", "_")
    file_name = f"{domain_clean}.png"
    screenshot_path = os.path.join(SCREENSHOT_FOLDER, file_name)

    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1280,720")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-logging")
    options.add_argument("--log-level=3")
    options.add_argument("--disable-software-rasterizer")
    options.add_experimental_option("excludeSwitches", ["enable-logging"])

    service = Service(ChromeDriverManager().install())
    import subprocess
    service.creation_flags = subprocess.CREATE_NO_WINDOW
    service.log_path = os.devnull

    try:
        with open(os.devnull, 'w') as devnull, contextlib.redirect_stderr(devnull), contextlib.redirect_stdout(devnull):
            driver = webdriver.Chrome(service=service, options=options)
            if fallback:
                driver.get(f"file:///{fallback}")
            else:
                driver.get(site)
            time.sleep(2)
            driver.save_screenshot(screenshot_path)
    except Exception as e:
        print(f"⚠️ Screenshot capture failed: {e}")
    finally:
        try:
            driver.quit()
        except:
            pass

    print(f"✅ Screenshot saved: {screenshot_path}")
    return screenshot_path

def create_fallback_html(site, reason):
    domain_clean = site.split("//")[-1].split("/")[0].replace(".", "_")
    fallback_file = os.path.join(SCREENSHOT_FOLDER, f"{domain_clean}_fallback.html")
    with open(fallback_file, 'w', encoding='utf-8') as f:
        f.write(f"""
        <html>
        <head><title>Website Down</title></head>
        <body>
        <h1 style='color:red;text-align:center;margin-top:200px;'>No data retrieved - {site} is Down</h1>
        <p style='text-align:center;color:black;font-size:20px;margin-top:50px;'>Reason: {reason}</p>
        </body>
        </html>
        """)
    return fallback_file

def send_single_email_alert(down_sites_info, receiver_email):
    if not down_sites_info:
        print("✅ No down sites to report, skipping email.")
        return

    body_lines = ["The following websites are down:\n"]
    attachments = []

    for idx, info in enumerate(down_sites_info, start=1):
        site = info['site']
        reason = info['reason']
        body_lines.append(f"{idx}. {site}\nReason: {reason}\n\n")
        screenshot_path = info['screenshot_path']

        if screenshot_path and os.path.exists(screenshot_path):
            with open(screenshot_path, 'rb') as f:
                data = f.read()
            encoded_file = base64.b64encode(data).decode()
            ext = os.path.splitext(screenshot_path)[1].lower()
            mime_type = "image/png" if ext == ".png" else "application/octet-stream"
            attachment = Attachment(
                FileContent(encoded_file),
                FileName(os.path.basename(screenshot_path)),
                FileType(mime_type),
                Disposition('attachment')
            )
            attachments.append(attachment)

    from datetime import datetime

    subject = f"Website Down Alert - {datetime.now().strftime('%d-%m-%Y %H:%M')}"
    footer = "\n---\nThis is an automated monitoring alert from your system."

    message = Mail(
        from_email=EMAIL_SENDER,
        to_emails=receiver_email,
        subject=subject,
        plain_text_content="".join(body_lines) + footer,
        html_content="<pre>" + "".join(body_lines) + footer + "</pre>"
    )

    from sendgrid.helpers.mail import ReplyTo
    message.reply_to = ReplyTo(EMAIL_SENDER)

    for att in attachments:
        message.add_attachment(att)

    try:
        sg = SendGridAPIClient(SENDGRID_API_KEY)
        response = sg.send(message)
        if 200 <= response.status_code < 300:
            print(f"✅ Consolidated alert email sent successfully to {receiver_email}.")
        else:
            print(f"⚠️ Failed to send alert email. Status: {response.status_code}, Body: {response.body}")
    except Exception as e:
        print(f"⚠️ Exception while sending consolidated alert email: {e}")

def main():
    if not os.path.exists('websites.txt'):
        print("websites.txt file not found. Please create it with a list of URLs to monitor.")
        return
    receiver_email = input("Enter receiver email for alerts: ").strip()
    with open('websites.txt', 'r') as file:
        sites = [line.strip() for line in file if line.strip()]
    down_sites_info = []
    fallback_files_to_delete = []
    for site in sites:
        result = check_website(site)
        if result is True:
            continue
        else:
            reason = result if isinstance(result, str) else "Unknown error"
            if ping_website(site):
                print(f"{site} is reachable via ping, capturing screenshot for logs...")
                screenshot_path = take_screenshot(site)   # Take actual website screenshot even though ping succeeded
                continue


            else:
                print("Waiting 1 minute before retrying...")
                time.sleep(60)
                retry_result = check_website(site)
                if retry_result is True:
                    print(f"{site} is back up, no alert needed.")
                    continue
                else:
                    reason = retry_result if isinstance(retry_result, str) else reason
                    fallback_html = create_fallback_html(site, reason)
                    fallback_files_to_delete.append(fallback_html)
                    screenshot_path = take_screenshot(site, fallback=fallback_html)
                    down_sites_info.append({
                        'site': site,
                        'reason': reason,
                        'screenshot_path': screenshot_path
                    })
    if down_sites_info:
        send_single_email_alert(down_sites_info, receiver_email)
    else:
        print("✅ All websites are up. No alerts sent.")
    for file_path in fallback_files_to_delete:
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except:
            pass

if __name__ == "__main__":
    main()