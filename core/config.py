from dotenv import load_dotenv
import os

load_dotenv()


class Settings:
    AUTH_DB_URL = os.getenv("AUTH_DB_URL")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
    JWT_ALGOITHM = os.getenv("JWT_ALGORITHM")
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES = os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES")


settings = Settings()
