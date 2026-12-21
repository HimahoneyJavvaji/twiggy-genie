
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.models import User, UserProfile, Cart
from app.schemas.auth import (
    UserRegister,
    UserLogin,
    EvalTokenRequest,
    TokenResponse,
    LoginResponse,
    ProfileResponse
)
from app.services.auth_service import (
    hash_password,
    verify_password,
    create_access_token
)
from app.api.dependencies import get_current_user


router = APIRouter(prefix="/api", tags=["Authentication"])


def create_user_with_profile(
    db: Session,
    email: str,
    password: str,
    city: str,
    diet: str,
    allergens: list[str],
    budget: int,
    full_name: str | None = None,
    address: str | None = None
):
    user = User(
        email=email,
        password_hash=hash_password(password)
    )

    db.add(user)
    db.flush()

    profile = UserProfile(
        user_id=user.id,
        full_name=full_name,
        address=address,
        city=city,
        diet=diet,
        allergens=allergens,
        default_budget=budget
    )

    cart = Cart(user_id=user.id)

    db.add(profile)
    db.add(cart)

    return user


@router.post("/auth/register", response_model=LoginResponse)
def register(
    request: UserRegister,
    db: Session = Depends(get_db)
):
    existing = db.query(User).filter(
        User.email == request.email
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    try:
        user = create_user_with_profile(
            db=db,
            email=request.email,
            password=request.password,
            city=request.city,
            diet=request.diet,
            allergens=request.allergens,
            budget=request.default_budget,
            full_name=request.full_name,
            address=request.address
        )

        db.commit()
        db.refresh(user)

        return LoginResponse(
            access_token=create_access_token(user.id)
        )

    except Exception:
        db.rollback()
        raise


@router.post("/auth/login", response_model=LoginResponse)
def login(
    request: UserLogin,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == request.email
    ).first()

    if not user or not verify_password(
        request.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Account is inactive"
        )

    return LoginResponse(
        access_token=create_access_token(user.id)
    )


@router.post("/eval/token", response_model=TokenResponse)
def create_evaluation_token(
    request: EvalTokenRequest,
    db: Session = Depends(get_db)
):
    # A unique account is created for every evaluation request.
    email = f"eval-{uuid4().hex}@twiggy.local"

    try:
        user = create_user_with_profile(
            db=db,
            email=email,
            password=uuid4().hex,
            city=request.city,
            diet=request.diet,
            allergens=request.allergens,
            budget=request.budget
        )

        db.commit()
        db.refresh(user)

        token = create_access_token(user.id)

        return TokenResponse(token=token)

    except Exception:
        db.rollback()
        raise


@router.get("/auth/me", response_model=ProfileResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    profile = current_user.profile

    if profile is None:
        raise HTTPException(
            status_code=404,
            detail="Profile not found"
        )

    return ProfileResponse(
        full_name=profile.full_name,
        address=profile.address,
        city=profile.city,
        diet=profile.diet,
        allergens=profile.allergens,
        default_budget=profile.default_budget
    )
