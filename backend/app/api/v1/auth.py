from fastapi import APIRouter, HTTPException, Depends, Response, Request
from sqlalchemy.orm import Session
from app.core import security
from app.db import models, schemas
from app.db.base import Base
from app.core.config import settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi import status

# Database Session
SQLALCHEMY_DATABASE_URL = f"postgresql://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}@{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}"
engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/register", response_model=schemas.User)
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.username == user_in.username).first():
        raise HTTPException(status_code=400, detail="Username already registered")
    if db.query(models.User).filter(models.User.email == user_in.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed_password = security.get_password_hash(user_in.password)
    user = models.User(username=user_in.username, email=user_in.email, hashed_password=hashed_password)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.post("/login")
def login(user_in: schemas.UserCreate, response: Response, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(
        (models.User.username == user_in.username) | (models.User.email == user_in.username) | (models.User.email == getattr(user_in, "email", None))
    ).first()
    if not db_user or not security.verify_password(user_in.password, db_user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username/email or password")
    token_payload = {
        "sub": db_user.username,
        "user_id": db_user.id,
        "email": db_user.email,
        "is_verified": db_user.is_verified,
    }
    access_token = security.create_access_token(token_payload)
    # Set HTTP-only secure cookie
    response.set_cookie(key="access_token", value=access_token, httponly=True, max_age=60*60*24*14, samesite="lax")
    return {"msg": "Login successful", "is_verified": db_user.is_verified}

@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(key="access_token")
    return {"msg": "Logged out"}

@router.get("/me", response_model=schemas.User)
def me(request: Request, db: Session = Depends(get_db)):
    user = security.get_current_user(request, db)
    return user

@router.post("/verify-email")
def verify_email_stub(email: str):
    # For production, implement email sending & verification here
    return {"msg": f"Verification link sent to {email} (stub)."}
