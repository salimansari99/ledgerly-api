from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import LoginRequestDto, LoginResponseDto, UserResponseDto
from app.core.db import get_session
from app.core.security import verify_password
from app.core.jwt_helper import create_access_token
from app.core.secure_middleware import get_current_user

auth_router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@auth_router.post("/login", response_model=LoginResponseDto)
def login_user(login_request_dto: LoginRequestDto, session: Session = Depends(get_session)):
    user = session.query(User).filter(User.email == login_request_dto.email).first()
    if not user or not verify_password(user.hashed_password, login_request_dto.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    access_token = create_access_token(data={
        "sub": str(user.id),
        "email": user.email
    })

    return LoginResponseDto(
        access_token=access_token,
        user=UserResponseDto.model_validate(user)
    )

@auth_router.get("/me", response_model=UserResponseDto)
def get_current_user_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user