import os
import sys

# Add This Project Paths to System
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from fastapi import FastAPI
from db import models, session
from routes.auth import auth_router


# Create FastAPI App
app = FastAPI()

# Converts all Schemas to Tables
models.Base.metadata.create_all(bind=session.engine)

# Auth Routes
app.include_router(auth_router)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="localhost", port=8080,reload=True)