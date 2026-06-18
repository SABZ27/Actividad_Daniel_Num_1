from fastapi import APIRouter, Depends, status                                                                                                                                                      #SABZ IS HERE
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from config.database import get_db
from schemas.user_schema import UserCreate, UserResponse, LoginRequest, Token
from services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Autenticación"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.register(user_data)

@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),  # ← Cambia esto
    db: Session = Depends(get_db)
):
    service = AuthService(db)
    # OAuth2PasswordRequestForm usa "username" en vez de "email"
    from schemas.user_schema import LoginRequest
    login_data = LoginRequest(email=form_data.username, password=form_data.password)
    return service.login(login_data)