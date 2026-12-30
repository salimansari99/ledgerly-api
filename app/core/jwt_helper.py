from fastapi import HTTPException, status
from jose import jwt
from jose.exceptions import JWEError
from datetime import datetime, timezone, timedelta

from app.config import settings

SECRET_KEY="my-secret-key"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRES_MINUTES=30

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({
        "exp": expire
    })

    encoded_token = jwt.encode(to_encode, settings.SECRET_KEY,
        algorithm=settings.ALGORITHM)
    return encoded_token

def verify_access_token(token:str):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM])
        return payload
    except JWEError:
        print("INvalid token!!")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"})




if __name__ == "__main__":
    print("this is main module", __name__)
    encoded_token = create_access_token({"name": "salim"})
    payload = verify_access_token(encoded_token)
    print(encoded_token)
    print(payload)

