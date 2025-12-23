# ErrorMessages
class ErrorMessages:
    PAYLOAD_REQUIRED = "Payload is required for generating JWT Token"
    INTERNAL_SERVER_ERROR = "Internal Server Error"
    TOKEN_REQUIRED_FOR_JWT_DECODING = "Token is Required for decoding JWT Token"
    REQUEST_OBJECT_REQUIRED = "Request object is required"
    AUTHORIZATION_HEADER_MISSING = "Authorization Header is Missing"
    INVALID_AUTHORIZATION_TOKEN = "Invalid Token"
    EXPIRED_AUTHORIZATION_TOKEN = "Expired Token"
    USER_ALREADY_EXIST = "User Already Exists"
    USER_NOT_FOUND = "User not Found"
    INVALID_CREDENTIALS = "Invalid User Credentials"
    SESSION_NOT_FOUND = "Session not Found"
    SESSION_EXPIRED = "Session Expired. Please Login Again"


# SuccessMessages
class SuccessMessages:
    USER_CREATED_SUCCESSFULLY = "User Registered Successfully"
