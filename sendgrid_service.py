import os
import base64

from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import (
    Mail,
    Attachment,
    FileContent,
    FileName,
    FileType,
    Disposition,
    ReplyTo
)


def send_email(
    api_key,
    sender_email,
    receiver_email,
    subject,
    body,
    attachments=None
):
    message = Mail(
        from_email=sender_email,
        to_emails=receiver_email,
        subject=subject,
        plain_text_content=body,
        html_content="<pre>" + body + "</pre>"
    )

    message.reply_to = ReplyTo(sender_email)

    if attachments:

        for file_path in attachments:

            if not os.path.exists(file_path):
                print(
                    f"⚠️ Attachment not found: {file_path}"
                )
                continue

            with open(file_path, "rb") as file:
                data = file.read()

            encoded_file = base64.b64encode(
                data
            ).decode()

            ext = os.path.splitext(
                file_path
            )[1].lower()

            if ext == ".png":
                mime_type = "image/png"

            elif ext in [".jpg", ".jpeg"]:
                mime_type = "image/jpeg"

            else:
                mime_type = "application/octet-stream"

            attachment = Attachment(
                FileContent(encoded_file),
                FileName(
                    os.path.basename(file_path)
                ),
                FileType(mime_type),
                Disposition("attachment")
            )

            message.add_attachment(
                attachment
            )

    try:

        sg = SendGridAPIClient(api_key)

        response = sg.send(message)

        if 200 <= response.status_code < 300:

            print(
                f"✅ SendGrid email sent successfully "
                f"to {receiver_email}."
            )

            return True

        else:

            print(
                f"⚠️ SendGrid failed. "
                f"Status: {response.status_code}"
            )

            print(
                f"Response: {response.body}"
            )

            return False

    except Exception as e:

        print(
            f"⚠️ SendGrid email error: {e}"
        )

        return False