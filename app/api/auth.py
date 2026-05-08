from app.core.dependencies import get_current_user
from fastapi import Depends, HTTPException, APIRouter, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.services.auth import AuthService
from app.schemas.user import UserResponse
from app.models.user import User
from app.schemas.auth import UserLogin, UserRegister, Token, RefreshToken

router = APIRouter(prefix="/auth", tags = ["auth"])

@router.post("/register", response_model=UserResponse)
async def user_register(data: UserRegister, db: AsyncSession = Depends(get_db)):
    service = AuthService(db=db)

    try:
        new_user = await service.register(data=data)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    return new_user

@router.post("/login", response_model=Token)
async def user_login(data: UserLogin, db: AsyncSession = Depends(get_db)):
    service = AuthService(db=db)

    try:
        token = await service.login(data=data)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    
    return token

@router.post("/logout")
async def user_logout(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = AuthService(db=db)

    try:
        await service.logout(user)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    
    return {"message": "logged out successfully"}
        
@router.post("/refresh", response_model=Token)
async def refresh_token(data: RefreshToken, db: AsyncSession = Depends(get_db)):
    service = AuthService(db=db)

    try:
        new_token = await service.refresh(data.refresh_token)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    
    return new_token
