import os
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database.connection import get_db
from models.user import User
from models.email_account import EmailAccount
from auth.security import get_current_user
from email_services.gmail_service import get_gmail_auth_url, exchange_gmail_code
from email_services.zoho_service import get_zoho_auth_url, exchange_zoho_code

router = APIRouter(prefix="/api/integrations", tags=["Integrations"])

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")

# Temporary storage for OAuth state (in production, use Redis or DB)
_oauth_state = {}


class GmailConnectRequest(BaseModel):
    client_id: str
    client_secret: str


class ZohoConnectRequest(BaseModel):
    client_id: str
    client_secret: str


@router.get("")
def get_integrations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    accounts = db.query(EmailAccount).filter(
        EmailAccount.user_id == current_user.id
    ).all()
    return [a.to_dict() for a in accounts]


@router.post("/gmail/connect")
def connect_gmail(
    req: GmailConnectRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    redirect_uri = f"{BACKEND_URL}/api/integrations/gmail/callback"

    # Store credentials temporarily for callback
    _oauth_state[f"gmail_{current_user.id}"] = {
        "client_id": req.client_id,
        "client_secret": req.client_secret,
        "user_id": current_user.id,
    }

    auth_url = get_gmail_auth_url(req.client_id, req.client_secret, redirect_uri)
    return {"auth_url": auth_url}


@router.get("/gmail/callback")
async def gmail_callback(
    code: str = None,
    error: str = None,
    state: str = None,
    db: Session = Depends(get_db),
):
    if error:
        return RedirectResponse(f"{FRONTEND_URL}/integrations?error={error}")

    if not code:
        return RedirectResponse(f"{FRONTEND_URL}/integrations?error=no_code")

    # Find the most recent OAuth state
    user_state = None
    user_key = None
    for key, val in _oauth_state.items():
        if key.startswith("gmail_"):
            user_state = val
            user_key = key
            break

    if not user_state:
        return RedirectResponse(f"{FRONTEND_URL}/integrations?error=no_state")

    try:
        redirect_uri = f"{BACKEND_URL}/api/integrations/gmail/callback"
        tokens = exchange_gmail_code(
            user_state["client_id"],
            user_state["client_secret"],
            code,
            redirect_uri,
        )

        # Create email account record
        account = EmailAccount(
            user_id=user_state["user_id"],
            provider="gmail",
            email_address=tokens.get("email", ""),
            client_id=user_state["client_id"],
        )
        account.set_client_secret(user_state["client_secret"])
        account.set_access_token(tokens.get("access_token", ""))
        account.set_refresh_token(tokens.get("refresh_token", ""))

        db.add(account)
        db.commit()

        # Clean up state
        del _oauth_state[user_key]

        return RedirectResponse(f"{FRONTEND_URL}/integrations?success=gmail")
    except Exception as e:
        print(f"[Gmail Callback] Error: {e}")
        return RedirectResponse(f"{FRONTEND_URL}/integrations?error=callback_failed")


@router.post("/zoho/connect")
def connect_zoho(
    req: ZohoConnectRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    redirect_uri = f"{BACKEND_URL}/api/integrations/zoho/callback"

    _oauth_state[f"zoho_{current_user.id}"] = {
        "client_id": req.client_id,
        "client_secret": req.client_secret,
        "user_id": current_user.id,
    }

    auth_url = get_zoho_auth_url(req.client_id, redirect_uri)
    return {"auth_url": auth_url}


@router.get("/zoho/callback")
async def zoho_callback(
    code: str = None,
    error: str = None,
    db: Session = Depends(get_db),
):
    if error:
        return RedirectResponse(f"{FRONTEND_URL}/integrations?error={error}")

    if not code:
        return RedirectResponse(f"{FRONTEND_URL}/integrations?error=no_code")

    user_state = None
    user_key = None
    for key, val in _oauth_state.items():
        if key.startswith("zoho_"):
            user_state = val
            user_key = key
            break

    if not user_state:
        return RedirectResponse(f"{FRONTEND_URL}/integrations?error=no_state")

    try:
        redirect_uri = f"{BACKEND_URL}/api/integrations/zoho/callback"
        tokens = await exchange_zoho_code(
            user_state["client_id"],
            user_state["client_secret"],
            code,
            redirect_uri,
        )

        account = EmailAccount(
            user_id=user_state["user_id"],
            provider="zoho",
            client_id=user_state["client_id"],
        )
        account.set_client_secret(user_state["client_secret"])
        account.set_access_token(tokens.get("access_token", ""))
        account.set_refresh_token(tokens.get("refresh_token", ""))

        db.add(account)
        db.commit()

        del _oauth_state[user_key]

        return RedirectResponse(f"{FRONTEND_URL}/integrations?success=zoho")
    except Exception as e:
        print(f"[Zoho Callback] Error: {e}")
        return RedirectResponse(f"{FRONTEND_URL}/integrations?error=callback_failed")


@router.delete("/{account_id}")
def disconnect_integration(
    account_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    account = db.query(EmailAccount).filter(
        EmailAccount.id == account_id,
        EmailAccount.user_id == current_user.id,
    ).first()
    if not account:
        raise HTTPException(status_code=404, detail="Integration not found")

    db.delete(account)
    db.commit()
    return {"message": "Integration disconnected"}
