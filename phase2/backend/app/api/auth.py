from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models import User
from app.schemas.auth import (
    SignupIn, LoginIn, TokenPair, RefreshIn, UserOut, OnboardingIn, ProfileUpdateIn,
)
from app.services.security import (
    hash_password, verify_password, create_access_token, create_refresh_token, decode_token,
)
from app.services.auth_deps import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=TokenPair, status_code=201)
def signup(payload: SignupIn, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(409, "Email already registered")
    if db.query(User).filter(User.username == payload.username).first():
        raise HTTPException(409, "Username already taken")
    user = User(
        username=payload.username,
        email=payload.email,
        password_hash=hash_password(payload.password),
        city=payload.city,
        onboarded=0,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return TokenPair(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
    )


@router.post("/login", response_model=TokenPair)
def login(payload: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
    return TokenPair(
        access_token=create_access_token(user.id),
        refresh_token=create_refresh_token(user.id),
    )


@router.post("/refresh", response_model=TokenPair)
def refresh(payload: RefreshIn, db: Session = Depends(get_db)):
    data = decode_token(payload.refresh_token, expected_type="refresh")
    if data is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid refresh token")
    user_id = int(data["sub"])
    if not db.query(User).filter(User.id == user_id).first():
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found")
    return TokenPair(
        access_token=create_access_token(user_id),
        refresh_token=create_refresh_token(user_id),
    )


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.post("/onboarding", response_model=UserOut)
def onboarding(payload: OnboardingIn, user: User = Depends(get_current_user),
               db: Session = Depends(get_db)):
    user.preferred_cuisines = payload.preferred_cuisines
    user.preferred_price_range = payload.preferred_price_range
    user.dietary_preference = payload.dietary_preference
    user.spice_preference = payload.spice_preference
    user.favorite_dishes = payload.favorite_dishes
    if payload.city:
        user.city = payload.city
    if payload.latitude is not None:
        user.latitude = payload.latitude
    if payload.longitude is not None:
        user.longitude = payload.longitude
    user.onboarded = 1
    db.commit()
    db.refresh(user)
    return user


@router.put("/profile", response_model=UserOut)
def update_profile(payload: ProfileUpdateIn, user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    if payload.username and payload.username != user.username:
        if db.query(User).filter(User.username == payload.username).first():
            raise HTTPException(409, "Username already taken")
        user.username = payload.username
    for field in ("city", "profile_image", "latitude", "longitude"):
        val = getattr(payload, field)
        if val is not None:
            setattr(user, field, val)
    db.commit()
    db.refresh(user)
    return user
