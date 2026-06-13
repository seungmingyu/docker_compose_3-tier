from fastapi import APIRouter, Depends, Response, Request
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.user_schema import UserRegister, UserLogin, UserResponse
from app.models.user import User
from passlib.context import CryptContext
from itsdangerous import URLSafeSerializer
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/api/auth")

SECRET_KEY = "foodmate-secret-key"
serializer = URLSafeSerializer(SECRET_KEY)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


@router.post("/register")
def register(schema: UserRegister, response: Response, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == schema.email).first()
    if existing:
        return JSONResponse(status_code=400, content={"detail": "이미 사용 중인 이메일이에요."})

    user = User(
        email=schema.email,
        password=hash_password(schema.password),
        name=schema.name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    cookie_value = serializer.dumps(user.id)
    response.set_cookie(key="session", value=cookie_value, httponly=True, samesite="lax")
    return {"id": user.id, "email": user.email, "name": user.name}


@router.post("/login")
def login(schema: UserLogin, response: Response, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == schema.email).first()
    if not user or not verify_password(schema.password, user.password):
        return JSONResponse(status_code=401, content={"detail": "이메일 또는 비밀번호가 틀렸어요."})

    cookie_value = serializer.dumps(user.id)
    response.set_cookie(key="session", value=cookie_value, httponly=True, samesite="lax")
    return {"id": user.id, "email": user.email, "name": user.name}


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie("session")
    return {"message": "로그아웃 되었어요."}


@router.get("/me")
def get_me(request: Request, db: Session = Depends(get_db)):
    cookie = request.cookies.get("session")
    if not cookie:
        return JSONResponse(status_code=401, content={"detail": "로그인이 필요해요."})
    try:
        user_id = serializer.loads(cookie)
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return JSONResponse(status_code=401, content={"detail": "유저를 찾을 수 없어요."})
        return {"id": user.id, "email": user.email, "name": user.name}
    except Exception:
        return JSONResponse(status_code=401, content={"detail": "세션이 유효하지 않아요."})
