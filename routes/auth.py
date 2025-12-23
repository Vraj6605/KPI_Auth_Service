from fastapi import APIRouter, Depends, HTTPException, status,Request
from core.authenticate_middleware import authenticate_user
from db import models
from db.session import get_db
from sqlalchemy.orm import session
from schemas.user import (
    UserRegisterSchema,
    UserRegisterResponseSchema,
    UserLoginSchema,
    LoggoutSchema
)
from core.messages import ErrorMessages, SuccessMessages
from core.hash import hash_password, verify_password
from core.response import success_response, error_response
from core.jwt import generate_token

auth_router = APIRouter(prefix="/auth")


# Register user
@auth_router.post("/register")
def register_user(user_details: UserRegisterSchema, db: session = Depends(get_db)):
    # Extract user email from user_details
    user_email = user_details.email

    # User Exist in Database
    is_user_exist = (
        db.query(models.User).filter(models.User.email == user_email).first()
    )

    # if user exist then raise Exception that User Already Present
    if is_user_exist:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=ErrorMessages.USER_ALREADY_EXIST,
        )

    # Hash the new user password
    user_details.password = hash_password(user_details.password)

    # prepare new_user object
    new_user = models.User(**user_details.model_dump())

    try:
        # Add to the database
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorMessages.INTERNAL_SERVER_ERROR,
        )

    return success_response(
        UserRegisterResponseSchema.model_validate(new_user).model_dump(),
        status.HTTP_201_CREATED,
        SuccessMessages.USER_CREATED_SUCCESSFULLY,
    )


# Login User
@auth_router.post("/login")
def login_user(login_detail: UserLoginSchema, db: session = Depends(get_db)):
    # Extract user email from login details
    user_email = login_detail.email

    # Check if User Exist or not
    is_user_email_exist = (
        db.query(models.User)
        .filter(models.User.email == user_email, models.User.is_deleted == "false")
        .first()
    )

    # If user not present in db
    if not is_user_email_exist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=ErrorMessages.USER_NOT_FOUND
        )

    # Match User Password
    is_password_match = verify_password(
        login_detail.password, is_user_email_exist.password
    )

    if not is_password_match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=ErrorMessages.INVALID_CREDENTIALS,
        )

    # Prepare payload for Access Token
    payload = {"sub": is_user_email_exist.id, "email": is_user_email_exist.email}

    # Then Generate Access Token and Refresh Token
    access_token = generate_token(payload)  # Expire after 10 Minutes
    refresh_token = generate_token(
        payload, token_expire_time=86400
    )  # Expire after 1 Day

    # Now Create or Update Session for this User
    # Note : We Implemented Session management where only one user is logged in at a time.
    if len(is_user_email_exist.sessions) == 0:
        # If Login First Time
        new_session = models.UserSession(
            session=access_token,
            refresh_token=refresh_token,
            user_id=is_user_email_exist.id,
        )

        try:
            # Add to DB
            db.add(new_session)
            db.commit()
            db.refresh(new_session)
        except Exception:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=ErrorMessages.INTERNAL_SERVER_ERROR,
            )
    else:
        # Update Current Session
        session_object = is_user_email_exist.sessions[0]

        # update Access Token and refresh Token
        session_object.session = access_token
        session_object.refresh_token = refresh_token

        # Commit the Changes in User's Sessions
        db.commit()
        db.refresh(is_user_email_exist)

    return success_response(
        status=status.HTTP_200_OK,
        msg="User Logged In Successfully!",
        data={
            "access_token": is_user_email_exist.sessions[0].session,
            "refresh_token": is_user_email_exist.sessions[0].refresh_token,
        },
    )

# Logout User
@auth_router.post("/logout")
def logout_user(refresh_token:LoggoutSchema,user=Depends(authenticate_user),db:session = Depends(get_db)):
    
    # Extract User_id from user 
    user_id = user.get("sub")
    print(user_id)

    # Find session for current user
    is_session_exist = db.query(models.UserSession).filter(
        models.UserSession.user_id == user_id,
        models.UserSession.refresh_token == refresh_token.refresh_token
    ).first()

    # If session not found
    if not is_session_exist:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail=ErrorMessages.SESSION_NOT_FOUND
        )
    
    # Delete the session
    try:
        db.delete(is_session_exist)
        db.commit() 
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorMessages.INTERNAL_SERVER_ERROR,
        )
    
    return success_response(
        status=status.HTTP_200_OK,
        msg="User Logged Out Successfully!",
        data={}
    )

@auth_router.post("/refresh-token")
def refresh_access_token(refresh_token: LoggoutSchema, db: session = Depends(get_db)):
    # Find session with the given refresh token
    session_obj = db.query(models.UserSession).filter(
        models.UserSession.refresh_token == refresh_token.refresh_token
    ).first()

    # If session not found
    if not session_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=ErrorMessages.SESSION_NOT_FOUND,
        )

    # Prepare payload for Access Token
    payload = {"sub": session_obj.users.id, "email": session_obj.users.email}

    # Generate new Access Token
    new_access_token = generate_token(payload)

    # Update the session with new access token
    session_obj.session = new_access_token

    try:
        db.commit()
        db.refresh(session_obj)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorMessages.INTERNAL_SERVER_ERROR,
        )

    return success_response(
        status=status.HTTP_200_OK,
        msg="Access Token Refreshed Successfully!",
        data={"access_token": session_obj.session},
    )

@auth_router.get("/introspect")
def token_introspection(request:Request,db=Depends(get_db)):
    user = authenticate_user(request,db)
    return {"user": user}

@auth_router.get("/test")
def test_route(user=Depends(authenticate_user)):
    return {"user": user}
