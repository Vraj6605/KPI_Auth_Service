from fastapi import Request, HTTPException, status, Depends
from core.messages import ErrorMessages
from core.jwt import decode_token
from datetime import datetime, timezone
from db.session import get_db
from db import models

def authenticate_user(request: Request,db = Depends(get_db)):
    # Extract Auth Header from Request header
    auth_header = request.headers.get("Authorization")

    # Validate the Authorization Header
    if not auth_header:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=ErrorMessages.AUTHORIZATION_HEADER_MISSING,
        )

    # check that token is start with Bearer
    if not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=ErrorMessages.INVALID_AUTHORIZATION_TOKEN,
        )

    # Split Access Token
    access_token = auth_header.split(" ")[1]

    # Now decode Token
    payload = decode_token(access_token)
    # payload = request.state.user

    # Check Session
    is_session_exist = db.query(models.UserSession).filter(
        models.UserSession.session == access_token,
        models.UserSession.user_id == payload.get("sub"),
    ).first()

    # If session not found
    if not is_session_exist:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=ErrorMessages.SESSION_EXPIRED,
        )

    return payload
