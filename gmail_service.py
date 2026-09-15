import os
import base64
import mimetypes

from email.message import EmailMessage

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


SCOPES = [
    "https://www.googleapis.com/auth/gmail.send"
]

CREDENTIALS_FILE = "credentials.json"
TOKEN_FILE = "token.json"


def get_gmail_service():

    creds = None

    # Check whether we already have
    # a previously authorized account
    if os.path.exists(TOKEN_FILE):

        creds = Credentials.from_authorized_user_file(
            TOKEN_FILE,
            SCOPES
        )

    # If credentials are missing or invalid
    if not creds or not creds.valid:

        # Try refreshing existing credentials
        if (
            creds
            and creds.expired
            and creds.refresh_token
        ):

            creds.refresh(Request())

        else:

            if not os.path.exists(
                CREDENTIALS_FILE
            ):

                raise FileNotFoundError(
                    "\ncredentials.json was not found.\n"
                    "Download your Google OAuth Desktop "
                    "credentials from Google Cloud Console "
                    "and place credentials.json in the "
                    "project folder.\n"
                )

            # First-time Google authorization
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE,
                SCOPES
            )

            creds = flow.run_local_server(
                port=0
            )

        # Save credentials for future runs
        with open(
            TOKEN_FILE,
            "w"
        ) as token:

            token.write(
                creds.to_json()
            )

    service = build(
        "gmail",
        "v1",
        credentials=creds
    )

    return service


def send_email(
    receiver_email,
    subject,
    body,
    attachments=None
):

    try:

        service = get_gmail_service()

        message = EmailMessage()

        message["To"] = receiver_email
        message["Subject"] = subject

        message.set_content(body)

        # Add screenshots / attachments
        if attachments:

            for file_path in attachments:

                if not os.path.exists(
                    file_path
                ):

                    print(
                        f"⚠️ Attachment not found: "
                        f"{file_path}"
                    )

                    continue

                mime_type, _ = mimetypes.guess_type(
                    file_path
                )

                if mime_type is None:

                    mime_type = (
                        "application/octet-stream"
                    )

                main_type, sub_type = (
                    mime_type.split("/", 1)
                )

                with open(
                    file_path,
                    "rb"
                ) as file:

                    file_data = file.read()

                message.add_attachment(
                    file_data,
                    maintype=main_type,
                    subtype=sub_type,
                    filename=os.path.basename(
                        file_path
                    )
                )

        # Gmail API expects a Base64URL encoded
        # MIME email
        encoded_message = (
            base64.urlsafe_b64encode(
                message.as_bytes()
            )
            .decode()
        )

        gmail_message = {
            "raw": encoded_message
        }

        sent_message = (
            service.users()
            .messages()
            .send(
                userId="me",
                body=gmail_message
            )
            .execute()
        )

        print(
            f"✅ Gmail email sent successfully "
            f"to {receiver_email}."
        )

        print(
            f"Message ID: {sent_message['id']}"
        )

        return True

    except Exception as e:

        print(
            f"⚠️ Gmail email error: {e}"
        )

        return False