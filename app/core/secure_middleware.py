from fastapi import Request, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.db import get_session

security_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

def get_current_user(request: Request, token: str = Depends(security_scheme), session: Session = Depends(get_session)):
    from app.core.jwt_helper import verify_access_token
    from app.models.user import User

    try:
        payload = verify_access_token(token)
        user_id = payload.get("sub")
        email = payload.get("email")
        if user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

        user = session.query(User).filter(User.email == email).first()
        if user is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
        request.state.user = user
    except Exception as e:
        print("Error in getting user", e)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")