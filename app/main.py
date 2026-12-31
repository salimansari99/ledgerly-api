from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.schemas.api import ApiResponse

from app.core.db import Base, engine

#routers
from app.routers.expense import expense_router
from app.routers.user import user_router
from app.routers.auth import auth_router



# create tables
Base.metadata.create_all(bind=engine)


app = FastAPI(title=settings.APP_NAME)

origins = [
    "http://localhost:3000",
    "http://172.22.177.20:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(expense_router)
app.include_router(user_router)
app.include_router(auth_router)

@app.get("/")
def home():
    return {
        "message": "Hey!, I'm fastapi root",
        "success": True,
        "status": "OK"
    }

@app.get("/health", response_model=ApiResponse)
def health():
    response = ApiResponse(
        message="Health OK",
        success=True,
        status="Healthy"
    )
    return response