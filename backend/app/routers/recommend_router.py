from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.core.database import get_db
from app.schemas.user_schema import RecommendRequest
from app.models.user import Meal
from app.services.gemini import get_menu_recommendations
from itsdangerous import URLSafeSerializer
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/api/recommendations")

SECRET_KEY = "foodmate-secret-key"
serializer = URLSafeSerializer(SECRET_KEY)


def get_current_user_id(request: Request):
    cookie = request.cookies.get("session")
    if not cookie:
        return None
    try:
        return serializer.loads(cookie)
    except Exception:
        return None


@router.post("")
def recommend(schema: RecommendRequest, request: Request, db: Session = Depends(get_db)):
    user_id = get_current_user_id(request)
    if not user_id:
        return JSONResponse(status_code=401, content={"detail": "로그인이 필요해요."})

    since = datetime.now() - timedelta(days=4)
    recent_meals = (
        db.query(Meal.name)
        .filter(Meal.user_id == user_id, Meal.created_at >= since)
        .all()
    )
    recent_meal_names = [m.name for m in recent_meals]

    result = get_menu_recommendations(
        avoid_foods=schema.avoid_foods,
        mood=schema.mood,
        recent_meals=recent_meal_names,
    )
    return result
