from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from core.config import settings

# Get Auth DB URL From config file
AUTH_DB_URL = settings.AUTH_DB_URL

# Using this AUTH_DB_URL create engine
engine = create_engine(AUTH_DB_URL, echo=True)

# Now bind this engine and make session
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


# Now Make Dependency Function for Accessing DB Session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
