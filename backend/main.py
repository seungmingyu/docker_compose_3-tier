from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import engine, Base
from app.routers import auth_router, meal_router, recommend_router

app = FastAPI(title="FoodMate API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(meal_router.router)
app.include_router(recommend_router.router)

@app.get("/health")
def health_check():
    return {"status": "ok"}