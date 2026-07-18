import os
import httpx
from models.email_account import EmailAccount

ZOHO_AUTH_URL = "https://accounts.zoho.com/oauth/v2/auth"
ZOHO_TOKEN_URL = "https://accounts.zoho.com/oauth/v2/token"
ZOHO_MAIL_API = "https://mail.zoho.com/api"

ZOHO_SCOPES = "ZohoMail.messages.READ,ZohoMail.messages.CREATE,ZohoMail.accounts.READ"

FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")


def get_zoho_auth_url(client_id: str, redirect_uri: str) -> str:
    """Generate Zoho OAuth authorization URL."""
    params = (
        f"?response_type=code"
        f"&client_id={client_id}"
        f"&scope={ZOHO_SCOPES}"
        f"&redirect_uri={redirect_uri}"
        f"&access_type=offline"
        f"&prompt=consent"
    )
    return ZOHO_AUTH_URL + params


async def exchange_zoho_code(client_id: str, client_secret: str, code: str, redirect_uri: str) -> dict:
    """Exchange authorization code for tokens."""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                ZOHO_TOKEN_URL,
                data={
                    "grant_type": "authorization_code",
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "code": code,
                    "redirect_uri": redirect_uri,
                },
            )
            if response.status_code == 200:
                data = response.json()
                return {
                    "access_token": data.get("access_token", ""),
                    "refresh_token": data.get("refresh_token", ""),
                }
            else:
                print(f"[Zoho] Token exchange failed: {response.text}")
                return {}
    except Exception as e:
        print(f"[Zoho] Token exchange error: {e}")
        return {}


async def refresh_zoho_token(account: EmailAccount) -> str:
    """Refresh Zoho access token."""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                ZOHO_TOKEN_URL,
                data={
                    "grant_type": "refresh_token",
                    "client_id": account.client_id,
                    "client_secret": account.get_client_secret(),
                    "refresh_token": account.get_refresh_token(),
                },
            )
            if response.status_code == 200:
                data = response.json()
                return data.get("access_token", "")
            return ""
    except Exception as e:
        print(f"[Zoho] Token refresh error: {e}")
        return ""


async def get_zoho_account_id(access_token: str) -> str:
    """Get Zoho Mail account ID."""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                f"{ZOHO_MAIL_API}/accounts",
                headers={"Authorization": f"Zoho-oauthtoken {access_token}"},
            )
            if response.status_code == 200:
                data = response.json()
                accounts = data.get("data", [])
                if accounts:
                    return str(accounts[0].get("accountId", ""))
            return ""
    except Exception as e:
        print(f"[Zoho] Account ID error: {e}")
        return ""


async def fetch_zoho_messages(account: EmailAccount, max_results: int = 20) -> list:
    """Fetch recent emails from Zoho Mail."""
    try:
        access_token = account.get_access_token()
        account_id = await get_zoho_account_id(access_token)
        if not account_id:
            return []

        headers = {"Authorization": f"Zoho-oauthtoken {access_token}"}
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                f"{ZOHO_MAIL_API}/accounts/{account_id}/messages/view",
                headers=headers,
                params={"limit": max_results, "folderId": "inbox"},
            )
            if response.status_code == 200:
                data = response.json()
                messages = data.get("data", [])
                emails = []
                for msg in messages:
                    emails.append({
                        "message_id": str(msg.get("messageId", "")),
                        "thread_id": str(msg.get("conversationId", "")),
                        "sender": msg.get("fromAddress", ""),
                        "recipient": msg.get("toAddress", ""),
                        "subject": msg.get("subject", "No Subject"),
                        "body": msg.get("content", ""),
                        "snippet": msg.get("summary", ""),
                        "received_at": msg.get("receivedTime"),
                    })
                return emails
            return []
    except Exception as e:
        print(f"[Zoho] Fetch error: {e}")
        return []


async def send_zoho_reply(account: EmailAccount, to: str, subject: str, body: str, thread_id: str = None) -> bool:
    """Send reply via Zoho Mail API."""
    try:
        access_token = account.get_access_token()
        account_id = await get_zoho_account_id(access_token)
        if not account_id:
            return False

        headers = {
            "Authorization": f"Zoho-oauthtoken {access_token}",
            "Content-Type": "application/json",
        }

        email_data = {
            "fromAddress": account.email_address,
            "toAddress": to,
            "subject": f"Re: {subject}" if not subject.startswith("Re:") else subject,
            "content": body,
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{ZOHO_MAIL_API}/accounts/{account_id}/messages",
                headers=headers,
                json=email_data,
            )
            return response.status_code in (200, 201)
    except Exception as e:
        print(f"[Zoho] Send error: {e}")
        return False
