from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from app.models.user import User
from app.schemas.api_response import ApiResponse
from app.schemas.user import UserRequestDto, UserResponseDto, UserListResponseDto
from app.core.security import hash_password
from app.core.db import get_session

import logging

logger = logging.getLogger(__name__)

user_router = APIRouter(prefix="/users", tags=["users"])


#create user
@user_router.post("/", response_model=ApiResponse[UserResponseDto], status_code=status.HTTP_201_CREATED)
def create_user(user_request_dto: UserRequestDto, session: Session = Depends(get_session)):

    
    try:
         #1. check if username already exist
        existing_username = session.query(User).filter(User.username == user_request_dto.username).first()
        if existing_username:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="username already exists")
        #2. check if email already registered
        existing_email = session.query(User).filter(User.username == user_request_dto.email).first()
        if existing_email:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="email already registered")

        #3. hash the password
        hashed_pwd = hash_password(user_request_dto.hashed_password)

        # 4. Create user
        new_user = User(
            username=user_request_dto.username,
            email=user_request_dto.email,
            hashed_password=hashed_pwd
        )

         # 5. Save user
        session.add(new_user)
        session.commit()
        session.refresh(new_user)

         # 6. Convert SQLAlchemy model into Pydantic DTO
        user_response = UserResponseDto.model_validate(new_user)

        logger.info("User created successfully: %s", new_user.id)

        # 7. Return API response
        return ApiResponse[UserResponseDto](
            message="User created successfully",
            status="success",
            data=user_response
        )
    except HTTPException:
        session.rollback()
        raise
    except IntegrityError:
        session.rollback()
        logger.exception("User uniqueness constraint violation")

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email already exists"
        )
    except SQLAlchemyError:
        session.rollback()
        logger.exception("Database error while creating user")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database operation failed")

    except Exception:
        session.rollback()
        logger.exception("Unexpected error while creating user")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create user")


#get all users
@user_router.get("/", response_model=ApiResponse[UserListResponseDto])
def get_all_users(session: Session = Depends(get_session)):
    all_users = session.query(User).all()

    users_list = UserListResponseDto(
        users= [UserResponseDto.model_validate(u) for u in all_users]
    )

    return ApiResponse[UserListResponseDto](
        message="All users retrieved successfully",
        status="success",
        data=users_list
    )


#get user by id
@user_router.get("/{user_id}", response_model=ApiResponse[UserResponseDto])
def get_user_by_id(user_id: int, session:Session = Depends(get_session)):
    user = session.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    return ApiResponse[UserResponseDto](
        message="User retrieved successfully",
        status="success",
        data=user
    )




#update users
@user_router.put("/{user_id}", response_model=ApiResponse[UserResponseDto])
def update_user(user_id: int, user_request_dto: UserRequestDto, session: Session = Depends(get_session)):
    user = session.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=" User not found")

    try:
        #1. check user name is same
        if user_request_dto.username and user_request_dto.username != user.username:
            conflict = session.query(User).filter(User.username == user_request_dto.username).first()
            if conflict:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail="Username already taken"
                )

            user.username = user_request_dto.username
        #2. check if email is same
        if user_request_dto.email and user_request_dto.email != user.email:
            conflict = session.query(User).filter(User.email == user_request_dto.email).first()
            if conflict:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail="Email already taken"
                )
            user.email = user_request_dto.email

        #3. password check
        if user_request_dto.hashed_password:
            user.hashed_password = hash_password(user_request_dto.hashed_password)

        session.commit()
        session.refresh(user)

        return ApiResponse[UserResponseDto](
            message="User updated successfully",
            status="success",
            data=user
        )
    except Exception:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update user")

            
        

#delete users
@user_router.delete("/{user_id}", response_model=ApiResponse)
def delete_user(user_id: int, session: Session = Depends(get_session)):
    #1. find user exist
    user = session.query(User).filter(User.id == user_id).first()

    if not user: 
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    #2. delete user
    session.delete(user)
    session.commit()

    return ApiResponse(
        message="User deleted successfully",
        status="success"
    )
