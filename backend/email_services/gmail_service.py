import os
import base64
import json
from email.mime.text import MIMEText
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from models.email_account import EmailAccount, decrypt_value

GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.modify",
]

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")


def create_gmail_oauth_flow(client_id: str, client_secret: str, redirect_uri: str) -> Flow:
    """Create Google OAuth flow with user-provided credentials."""
    client_config = {
        "web": {
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uris": [redirect_uri],
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
        }
    }
    flow = Flow.from_client_config(client_config, scopes=GMAIL_SCOPES, redirect_uri=redirect_uri)
    return flow


def get_gmail_auth_url(client_id: str, client_secret: str, redirect_uri: str) -> str:
    """Generate Gmail OAuth authorization URL."""
    flow = create_gmail_oauth_flow(client_id, client_secret, redirect_uri)
    auth_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
    )
    return auth_url


def exchange_gmail_code(client_id: str, client_secret: str, code: str, redirect_uri: str) -> dict:
    """Exchange authorization code for tokens."""
    flow = create_gmail_oauth_flow(client_id, client_secret, redirect_uri)
    flow.fetch_token(code=code)
    credentials = flow.credentials
    return {
        "access_token": credentials.token,
        "refresh_token": credentials.refresh_token,
        "email": _get_gmail_profile(credentials),
    }


def _get_gmail_credentials(account: EmailAccount) -> Credentials:
    """Build Credentials from stored encrypted tokens."""
    return Credentials(
        token=account.get_access_token(),
        refresh_token=account.get_refresh_token(),
        token_uri="https://oauth2.googleapis.com/token",
        client_id=account.client_id,
        client_secret=account.get_client_secret(),
        scopes=GMAIL_SCOPES,
    )


def _get_gmail_profile(credentials: Credentials) -> str:
    """Get Gmail user email address."""
    try:
        service = build("gmail", "v1", credentials=credentials)
        profile = service.users().getProfile(userId="me").execute()
        return profile.get("emailAddress", "")
    except Exception as e:
        print(f"[Gmail] Profile error: {e}")
        return ""


def fetch_gmail_messages(account: EmailAccount, max_results: int = 50) -> list:
    """Fetch unread emails from the past 5 days from Gmail inbox."""
    from datetime import datetime, timedelta
    try:
        credentials = _get_gmail_credentials(account)
        service = build("gmail", "v1", credentials=credentials)

        # Build query: ALL emails from past 5 days (regardless of read status)
        five_days_ago = (datetime.utcnow() - timedelta(days=5)).strftime("%Y/%m/%d")
        query = f"after:{five_days_ago}"

        results = service.users().messages().list(
            userId="me", maxResults=max_results, labelIds=["INBOX"], q=query
        ).execute()

        messages = results.get("messages", [])
        emails = []

        for msg_ref in messages:
            msg = service.users().messages().get(
                userId="me", id=msg_ref["id"], format="full"
            ).execute()

            headers = {h["name"].lower(): h["value"] for h in msg.get("payload", {}).get("headers", [])}
            body = _extract_gmail_body(msg.get("payload", {}))

            emails.append({
                "message_id": msg.get("id", ""),
                "thread_id": msg.get("threadId", ""),
                # Preserve raw RFC Message-ID header for In-Reply-To threading
                "rfc_message_id": headers.get("message-id", ""),
                "sender": headers.get("from", ""),
                "recipient": headers.get("to", ""),
                "subject": headers.get("subject", "No Subject"),
                "body": body,
                "snippet": msg.get("snippet", ""),
                "received_at": msg.get("internalDate"),
            })

        print(f"[Gmail] Fetched {len(emails)} unread emails (past 5 days) for {account.email_address}")
        return emails
    except Exception as e:
        print(f"[Gmail] Fetch error: {e}")
        return []


def _extract_gmail_body(payload: dict) -> str:
    """Extract plain text body from Gmail message payload."""
    body = ""
    if "body" in payload and payload["body"].get("data"):
        body = base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="ignore")
    elif "parts" in payload:
        for part in payload["parts"]:
            if part.get("mimeType") == "text/plain" and part.get("body", {}).get("data"):
                body = base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="ignore")
                break
            elif part.get("mimeType") == "text/html" and part.get("body", {}).get("data") and not body:
                body = base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="ignore")
    return body


def send_gmail_reply(
    account: EmailAccount,
    to: str,
    subject: str,
    body: str,
    thread_id: str = None,
    original_message_id: str = None,
) -> bool:
    """
    Send a reply via Gmail API as a proper threaded reply.

    Fix: Set In-Reply-To and References headers so the reply appears
    under the original conversation thread in Gmail, not as a new email.
    """
    try:
        credentials = _get_gmail_credentials(account)
        service = build("gmail", "v1", credentials=credentials)

        # Ensure subject has Re: prefix
        reply_subject = f"Re: {subject}" if not subject.startswith("Re:") else subject

        message = MIMEText(body, "plain")
        message["to"] = to
        message["subject"] = reply_subject

        # - Thread Reply Headers ---------------------------------------------
        # In-Reply-To and References are required RFC 2822 headers so Gmail
        # correctly groups the reply under the original email conversation thread.
        if original_message_id:
            # Normalize: Gmail API message IDs don't have angle brackets,
            # but RFC headers require them.
            rfc_id = original_message_id if original_message_id.startswith("<") else f"<{original_message_id}>"
            message["In-Reply-To"] = rfc_id
            message["References"] = rfc_id

        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
        send_body = {"raw": raw}

        # threadId ensures Gmail API groups the message in the correct thread
        if thread_id:
            send_body["threadId"] = thread_id

        service.users().messages().send(userId="me", body=send_body).execute()
        print(f"[Gmail] Reply sent to {to} in thread {thread_id}", flush=True)
        return True

    except Exception as e:
        print(f"[Gmail] Send error: {e}")
        return False


def mark_gmail_as_read(account: EmailAccount, thread_id: str) -> bool:
    """
    Mark a Gmail thread as read by removing the UNREAD label.

    Fix: After a reply is sent, the entire thread should be marked as
    read in Gmail to keep the dashboard and Gmail inbox in sync.
    """
    if not thread_id:
        print("[Gmail] Error: No thread ID provided to mark_gmail_as_read", flush=True)
        return False
        
    try:
        credentials = _get_gmail_credentials(account)
        service = build("gmail", "v1", credentials=credentials)

        service.users().threads().modify(
            userId="me",
            id=thread_id,
            body={"removeLabelIds": ["UNREAD"]},
        ).execute()

        # Batch modify all messages in thread as a backup
        results = service.users().threads().get(userId="me", id=thread_id).execute()
        msg_ids = [m["id"] for m in results.get("messages", [])]
        if msg_ids:
            service.users().messages().batchModify(
                userId="me",
                body={"ids": msg_ids, "removeLabelIds": ["UNREAD"]}
            ).execute()

        print(f"[Gmail] Marked thread {thread_id} as read.", flush=True)
        return True

    except Exception as e:
        print(f"[Gmail] Mark-as-read error: {e}")
        return False
