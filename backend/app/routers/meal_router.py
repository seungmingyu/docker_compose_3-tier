from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from app.core.database import get_db
from app.schemas.user_schema import MealCreate
from app.models.user import Meal
from itsdangerous import URLSafeSerializer
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/api/meals")

SECRET_KEY = "foodmate-secret-key"
serializer = URLSafeSerializer(SECRET_KEY)

KST = timezone(timedelta(hours=9))

def get_current_user_id(request: Request):
    cookie = request.cookies.get("session")
    if not cookie:
        return None
    try:
        return serializer.loads(cookie)
    except Exception:
        return None

def get_meal_time_by_kst() -> str:
    hour = datetime.now(KST).hour
    if 6 <= hour < 10:
        return "morning"   # 06 ~ 09시 아침
    elif 10 <= hour < 15:
        return "lunch"     # 10 ~ 14시 점심
    elif 15 <= hour < 21:
        return "dinner"    # 15 ~ 20시 저녁
    else:
        return "snack"     # 21시 ~ 05시 야식

@router.get("")
def get_meals(request: Request, days: int = 4, db: Session = Depends(get_db)):
    user_id = get_current_user_id(request)
    if not user_id:
        return JSONResponse(status_code=401, content={"detail": "로그인이 필요해요."})

    since = datetime.now(KST) - timedelta(days=days)
    meals = (
        db.query(Meal)
        .filter(Meal.user_id == user_id, Meal.created_at >= since)
        .order_by(Meal.created_at.desc())
        .all()
    )
    return [
        {
            "id": m.id,
            "name": m.name,
            "meal_time": m.meal_time,
            "created_at": m.created_at.isoformat(),
        }
        for m in meals
    ]

@router.post("")
def add_meal(schema: MealCreate, request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user_id(request)
    if not user_id:
        return JSONResponse(status_code=401, content={"detail": "로그인이 필요해요."})

    meal_time = schema.meal_time if schema.meal_time else get_meal_time_by_kst()

    meal = Meal(user_id=user_id, name=schema.name, meal_time=meal_time)
    db.add(meal)
    db.commit()
    db.refresh(meal)
    return {
        "id": meal.id,
        "name": meal.name,
        "meal_time": meal.meal_time,
        "created_at": meal.created_at.isoformat(),
    }