from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from database.connection import get_db
from models.user import User
from auth.security import hash_password, verify_password, create_access_token, get_current_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


class SignupRequest(BaseModel):
    name: str
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


@router.post("/signup", response_model=AuthResponse)
def signup(req: SignupRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == req.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    user = User(
        name=req.name,
        email=req.email,
        password_hash=hash_password(req.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": str(user.id)})
    return AuthResponse(access_token=token, user=user.to_dict())


@router.post("/login", response_model=AuthResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    """Login endpoint for ReplyIQ."""

    print(f"[Auth] Login attempt for: {req.email}", flush=True)
    user = db.query(User).filter(User.email == req.email).first()
    if not user:
        print(f"[Auth] User not found: {req.email}", flush=True)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    
    print(f"[Auth] Verifying password for: {req.email}", flush=True)
    if not verify_password(req.password, user.password_hash):
        print(f"[Auth] Password mismatch for: {req.email}", flush=True)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    print(f"[Auth] Creating token for: {req.email}", flush=True)
    token = create_access_token({"sub": str(user.id)})
    
    print(f"[Auth] Preparing response for: {req.email}", flush=True)
    userData = user.to_dict()
    print(f"[Auth] Login successful for: {req.email}", flush=True)
    
    return AuthResponse(access_token=token, user=userData)


@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    return current_user.to_dict()
