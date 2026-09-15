import os
import requests
import time
import subprocess
import sys
import contextlib

from datetime import datetime

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

import gmail_service
import sendgrid_service


SCREENSHOT_FOLDER = os.path.join(
    os.getcwd(),
    "Screenshots"
)


if not os.path.exists(
    SCREENSHOT_FOLDER
):
    os.makedirs(
        SCREENSHOT_FOLDER
    )


def choose_email_provider():

    print("\n" + "=" * 50)
    print("📧 EMAIL CONFIGURATION")
    print("=" * 50)

    print("\nChoose an email provider:")

    print("1. Gmail")
    print("2. SendGrid")

    while True:

        choice = input(
            "\nEnter your choice (1 or 2): "
        ).strip()

        if choice == "1":

            print(
                "\n✅ Gmail selected."
            )

            print(
                "Your browser will open for "
                "Google authorization on the "
                "first run."
            )

            return "gmail", None, None

        elif choice == "2":

            print(
                "\n✅ SendGrid selected."
            )

            print(
                "\nPlease provide your "
                "SendGrid credentials."
            )

            api_key = input(
                "Enter your SendGrid API Key: "
            ).strip()

            sender_email = input(
                "Enter your verified sender email: "
            ).strip()

            if not api_key or not sender_email:

                print(
                    "\n❌ Both SendGrid API Key "
                    "and sender email are required."
                )

                continue

            return (
                "sendgrid",
                api_key,
                sender_email
            )

        else:

            print(
                "❌ Invalid choice. "
                "Please enter 1 or 2."
            )


def check_website(site):

    print(
        f"\n🔍 Checking {site}..."
    )

    try:

        response = requests.get(
            site,
            timeout=10
        )

        if response.status_code == 200:

            print(
                f"✅ {site} is UP. "
                f"Taking screenshot for logs..."
            )

            take_screenshot(site)

            return True

        else:

            print(
                f"⚠️ {site} returned status code "
                f"{response.status_code}."
            )

            return False

    except Exception as e:

        print(
            f"⚠️ {site} is DOWN. "
            f"Reason: {e}"
        )

        return str(e)


def ping_website(site):

    print(
        f"⚠️ {site} is DOWN. "
        f"Trying to ping..."
    )

    domain = (
        site
        .split("//")[-1]
        .split("/")[0]
    )

    try:

        output = subprocess.check_output(
            [
                "ping",
                "-n",
                "3",
                domain
            ],
            universal_newlines=True
        )

        if "TTL=" in output:

            print(
                f"✅ Ping to {domain} successful."
            )

            return True

        else:

            print(
                "⏳ Ping failed."
            )

            return False

    except Exception:

        print(
            "⏳ Ping failed."
        )

        return False


def take_screenshot(
    site,
    fallback=None
):

    domain_clean = (
        site
        .split("//")[-1]
        .split("/")[0]
        .replace(".", "_")
        .replace(";", "_")
    )

    file_name = (
        f"{domain_clean}.png"
    )

    screenshot_path = os.path.join(
        SCREENSHOT_FOLDER,
        file_name
    )

    options = Options()

    options.add_argument(
        "--headless=new"
    )

    options.add_argument(
        "--disable-gpu"
    )

    options.add_argument(
        "--window-size=1280,720"
    )

    options.add_argument(
        "--no-sandbox"
    )

    options.add_argument(
        "--disable-logging"
    )

    options.add_argument(
        "--log-level=3"
    )

    options.add_argument(
        "--disable-software-rasterizer"
    )

    options.add_experimental_option(
        "excludeSwitches",
        ["enable-logging"]
    )

    service = Service(
        ChromeDriverManager().install()
    )

    service.creation_flags = (
        subprocess.CREATE_NO_WINDOW
    )

    service.log_path = os.devnull

    driver = None

    try:

        with open(
            os.devnull,
            "w"
        ) as devnull:

            with contextlib.redirect_stderr(
                devnull
            ), contextlib.redirect_stdout(
                devnull
            ):

                driver = webdriver.Chrome(
                    service=service,
                    options=options
                )

                if fallback:

                    driver.get(
                        f"file:///{fallback}"
                    )

                else:

                    driver.get(site)

                time.sleep(2)

                driver.save_screenshot(
                    screenshot_path
                )

    except Exception as e:

        print(
            f"⚠️ Screenshot capture failed: {e}"
        )

    finally:

        if driver:

            try:
                driver.quit()

            except:
                pass

    print(
        f"✅ Screenshot saved: "
        f"{screenshot_path}"
    )

    return screenshot_path


def create_fallback_html(
    site,
    reason
):

    domain_clean = (
        site
        .split("//")[-1]
        .split("/")[0]
        .replace(".", "_")
    )

    fallback_file = os.path.join(
        SCREENSHOT_FOLDER,
        f"{domain_clean}_fallback.html"
    )

    with open(
        fallback_file,
        "w",
        encoding="utf-8"
    ) as f:

        f.write(
            f"""
            <html>

            <head>
                <title>Website Down</title>
            </head>

            <body>

            <h1 style="
                color:red;
                text-align:center;
                margin-top:200px;
            ">
                No data retrieved -
                {site} is Down
            </h1>

            <p style="
                text-align:center;
                color:black;
                font-size:20px;
                margin-top:50px;
            ">
                Reason: {reason}
            </p>

            </body>

            </html>
            """
        )

    return fallback_file


def send_single_email_alert(
    down_sites_info,
    receiver_email,
    email_provider,
    sendgrid_api_key=None,
    sendgrid_sender=None
):

    if not down_sites_info:

        print(
            "✅ No down sites to report, "
            "skipping email."
        )

        return

    body_lines = [
        "The following websites are down:\n"
    ]

    attachments = []

    for idx, info in enumerate(
        down_sites_info,
        start=1
    ):

        site = info["site"]

        reason = info["reason"]

        body_lines.append(
            f"{idx}. {site}\n"
            f"Reason: {reason}\n\n"
        )

        screenshot_path = (
            info["screenshot_path"]
        )

        if (
            screenshot_path
            and os.path.exists(
                screenshot_path
            )
        ):

            attachments.append(
                screenshot_path
            )

    subject = (
        "Website Down Alert - "
        f"{datetime.now().strftime('%d-%m-%Y %H:%M')}"
    )

    footer = (
        "\n---\n"
        "This is an automated monitoring "
        "alert from your system."
    )

    email_body = (
        "".join(body_lines)
        + footer
    )

    print(
        f"\n📧 Sending alert using "
        f"{email_provider}..."
    )

    if email_provider == "gmail":

        gmail_service.send_email(
            receiver_email=receiver_email,
            subject=subject,
            body=email_body,
            attachments=attachments
        )

    elif email_provider == "sendgrid":

        sendgrid_service.send_email(
            api_key=sendgrid_api_key,
            sender_email=sendgrid_sender,
            receiver_email=receiver_email,
            subject=subject,
            body=email_body,
            attachments=attachments
        )


def main():

    print("\n")
    print("=" * 60)
    print("       WEBSITE MONITORING AUTOMATION")
    print("=" * 60)

    # Check websites.txt
    if not os.path.exists(
        "websites.txt"
    ):

        print(
            "\n❌ websites.txt file not found."
        )

        print(
            "Please create websites.txt "
            "with one URL per line."
        )

        return

    # Choose email provider
    (
        email_provider,
        sendgrid_api_key,
        sendgrid_sender
    ) = choose_email_provider()

    # Receiver
    receiver_email = input(
        "\nEnter receiver email for alerts: "
    ).strip()

    if not receiver_email:

        print(
            "❌ Receiver email is required."
        )

        return

    # Read websites
    with open(
        "websites.txt",
        "r"
    ) as file:

        sites = [
            line.strip()
            for line in file
            if line.strip()
        ]

    if not sites:

        print(
            "❌ websites.txt is empty."
        )

        return

    print(
        f"\n🌐 Websites to monitor: "
        f"{len(sites)}"
    )

    down_sites_info = []

    fallback_files_to_delete = []

    # Check every website
    for site in sites:

        result = check_website(
            site
        )

        # Website is working
        if result is True:

            continue

        # Website request failed
        else:

            reason = (
                result
                if isinstance(
                    result,
                    str
                )
                else "Unknown error"
            )

            # Try ping
            if ping_website(site):

                print(
                    f"{site} is reachable "
                    f"via ping, capturing "
                    f"screenshot for logs..."
                )

                take_screenshot(
                    site
                )

                continue

            # Ping failed
            else:

                print(
                    "\n⏳ Waiting 1 minute "
                    "before retrying..."
                )

                time.sleep(1)

                retry_result = (
                    check_website(
                        site
                    )
                )

                # Website recovered
                if retry_result is True:

                    print(
                        f"✅ {site} is back up, "
                        f"no alert needed."
                    )

                    continue

                # Website still down
                else:

                    reason = (
                        retry_result
                        if isinstance(
                            retry_result,
                            str
                        )
                        else reason
                    )

                    fallback_html = (
                        create_fallback_html(
                            site,
                            reason
                        )
                    )

                    fallback_files_to_delete.append(
                        fallback_html
                    )

                    screenshot_path = (
                        take_screenshot(
                            site,
                            fallback=fallback_html
                        )
                    )

                    down_sites_info.append(
                        {
                            "site": site,
                            "reason": reason,
                            "screenshot_path":
                                screenshot_path
                        }
                    )

    # Send one consolidated email
    if down_sites_info:

        send_single_email_alert(
            down_sites_info,
            receiver_email,
            email_provider,
            sendgrid_api_key,
            sendgrid_sender
        )

    else:

        print(
            "\n✅ All websites are up."
        )

        print(
            "📧 No alerts sent."
        )

    # Delete temporary fallback HTML files
    for file_path in (
        fallback_files_to_delete
    ):

        try:

            if os.path.exists(
                file_path
            ):

                os.remove(
                    file_path
                )

        except:

            pass

    print(
        "\n" + "=" * 60
    )

    print(
        "Monitoring completed."
    )

    print(
        "=" * 60
    )


if __name__ == "__main__":

    main()