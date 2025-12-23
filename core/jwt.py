import jwt
from core.config import settings
from fastapi import HTTPException, status
from core.messages import ErrorMessages
from datetime import datetime, timezone, timedelta

JWT_SECRET_KEY = settings.JWT_SECRET_KEY
JWT_ALGORITHM = settings.JWT_ALGOITHM
JWT_ACCESS_TOKEN_EXPIRE_MINUTES = settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES


# Create Access Token
def generate_token(
    payload: dict, token_expire_time: int = JWT_ACCESS_TOKEN_EXPIRE_MINUTES
):
    # Validate the Payload
    if not payload or not isinstance(payload, dict):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=ErrorMessages.PAYLOAD_REQUIRED,
        )

    # Add Token Expire Time
    payload["exp"] = datetime.now(timezone.utc) + timedelta(
        minutes=int(token_expire_time)
    )

    try:
        # Generate Access Token
        token = jwt.encode(payload=payload, key=JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
        return token
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorMessages.INTERNAL_SERVER_ERROR,
        )


# Verify Token and return payload
def decode_token(token: str):
    # Validate Token
    if not token:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=ErrorMessages.TOKEN_REQUIRED_FOR_JWT_DECODING,
        )

    try:
        # now decode the token and get payload
        payload = jwt.decode(token, JWT_SECRET_KEY, JWT_ALGORITHM)
        return payload
        
    except jwt.exceptions.InvalidSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=ErrorMessages.INVALID_AUTHORIZATION_TOKEN,
        )
    except jwt.exceptions.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=ErrorMessages.INVALID_AUTHORIZATION_TOKEN,
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorMessages.INTERNAL_SERVER_ERROR,
        )
