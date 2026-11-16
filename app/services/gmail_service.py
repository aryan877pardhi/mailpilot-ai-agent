
import os
import base64

from email.mime.text import MIMEText
from email.utils import parseaddr
from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


# --------------------------------------------------
# Configuration
# --------------------------------------------------

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../")
)

CREDENTIALS_FILE = os.path.join(BASE_DIR, "credentials.json")
TOKEN_FILE = os.path.join(BASE_DIR, "token.json")

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
]
load_dotenv()


def ensure_gmail_enabled():
    """Block all Gmail operations in public demo mode."""
    if os.getenv("DEMO_MODE", "false").strip().lower() == "true":
        raise RuntimeError(
            "Gmail access is disabled while DEMO_MODE=true."
        )



# --------------------------------------------------
# Gmail Authentication
# --------------------------------------------------

def get_gmail_service():
    ensure_gmail_enabled()


    creds = None

    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(
            TOKEN_FILE,
            SCOPES
        )

    if not creds or not creds.valid:

        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())

        else:
            if not os.path.exists(CREDENTIALS_FILE):
                raise FileNotFoundError(
                    "credentials.json not found in project root."
                )

            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE,
                SCOPES
            )

            creds = flow.run_local_server(port=0)

        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())

    return build(
        "gmail",
        "v1",
        credentials=creds
    )


# --------------------------------------------------
# Decode Gmail Message Body
# --------------------------------------------------

def decode_body(part):

    mime = part.get("mimeType", "")
    data = part.get("body", {}).get("data")

    if mime == "text/plain" and data:

        decoded = base64.urlsafe_b64decode(
            data + "=" * (-len(data) % 4)
        )

        return decoded.decode(
            "utf-8",
            errors="replace"
        )

    return "\n".join(
        decode_body(child)
        for child in part.get("parts", [])
    )


# --------------------------------------------------
# Fetch Emails
# --------------------------------------------------

def fetch_emails(max_results=10, label_name="Mailpilot-test"):
    ensure_gmail_enabled()
    service = get_gmail_service()

    labels_response = service.users().labels().list(
        userId="me"
    ).execute()

    label_map = {
        label["name"]: label["id"]
        for label in labels_response.get("labels", [])
    }

    label_id = label_map.get(label_name)

    if not label_id:
        raise ValueError(
            f"Gmail label '{label_name}' not found. "
            "Please create this label in Gmail."
        )

    response = service.users().messages().list(
        userId="me",
        labelIds=[label_id],
        maxResults=max_results
    ).execute()

    emails = []

    for message in response.get("messages", []):

        details = service.users().messages().get(
            userId="me",
            id=message["id"],
            format="full"
        ).execute()

        payload = details.get("payload", {})
        headers = payload.get("headers", [])

        header_map = {
            h["name"].lower(): h["value"]
            for h in headers
        }

        emails.append({
            "id": message["id"],
            "thread_id": details.get("threadId"),
            "message_id": header_map.get("message-id", ""),
            "references": header_map.get("references", ""),
            "sender": header_map.get("from", ""),
            "subject": header_map.get("subject", ""),
            "date": header_map.get("date", ""),
            "body": decode_body(payload) or details.get("snippet", "")
        })

    return emails


# --------------------------------------------------
# Send Reply in Existing Gmail Thread
# --------------------------------------------------

def send_reply(original_email: dict, reply_body: str) -> dict:
    ensure_gmail_enabled()
    if not original_email:
        raise ValueError("Original email information is missing.")

    if not reply_body or not reply_body.strip():
        raise ValueError("Reply message cannot be empty.")

    original_email_id = original_email.get("id")
    thread_id = original_email.get("thread_id")

    if not original_email_id or not thread_id:
        raise ValueError(
            "Original Gmail message ID or thread ID is missing."
        )

    # Extract recipient email address
    sender = original_email.get("sender", "")
    recipient = parseaddr(sender)[1]

    if not recipient or "@" not in recipient:
        raise ValueError(
            "Could not identify a valid recipient email address."
        )

    # Prepare reply subject
    original_subject = original_email.get("subject", "").strip()

    if original_subject.lower().startswith("re:"):
        reply_subject = original_subject
    else:
        reply_subject = f"Re: {original_subject}"

    # Build email
    mime_message = MIMEText(
        reply_body.strip(),
        "plain",
        "utf-8"
    )

    mime_message["To"] = recipient
    mime_message["Subject"] = reply_subject

    # Preserve Gmail conversation threading
    original_message_id = original_email.get("message_id", "").strip()
    references = original_email.get("references", "").strip()

    if original_message_id:
        mime_message["In-Reply-To"] = original_message_id

        if references:
            references = f"{references} {original_message_id}"
        else:
            references = original_message_id

        mime_message["References"] = references

    # Encode MIME message
    raw_message = base64.urlsafe_b64encode(
        mime_message.as_bytes()
    ).decode("utf-8")

    # Send through Gmail API
    service = get_gmail_service()

    result = service.users().messages().send(
        userId="me",
        body={
            "raw": raw_message,
            "threadId": thread_id
        }
    ).execute()

    return {
        "success": True,
        "message_id": result.get("id"),
        "thread_id": result.get("threadId"),
        "recipient": recipient,
        "subject": reply_subject
    }
