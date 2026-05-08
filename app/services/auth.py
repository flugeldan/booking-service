from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.user import UserRepository
from app.repositories.refresh_token import RefreshTokenRepository
from app.schemas.auth import UserRegister, UserLogin
from app.schemas.auth import Token
from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token
from datetime import datetime, timezone
class AuthService:
    def __init__(self, db: AsyncSession):
        self.user_repo = UserRepository(db)
        self.token_repo = RefreshTokenRepository(db)
    
    async def register(self, data: UserRegister) -> User:
        exists = await self.user_repo.get_by_email(data.email)
        if exists:
            raise ValueError("Пользователь с таким email уже существует")

        
        user = User(email=data.email, hashed_password=hash_password(data.password),
                    first_name=data.first_name, last_name=data.last_name)
        
        user = await self.user_repo.create(user)
        return user
    
    async def login(self, data: UserLogin):
        user = await self.user_repo.get_by_email(data.email)

        if not user:
            raise ValueError("Пользователя с таким email/паролем не существует")
        matches =verify_password(data.password, user.hashed_password)
        if not matches:
            raise ValueError("Пользователя с таким email/паролем не существует")
        
        
        
        new_acces_token = create_access_token(user.id)
        new_refresh_token = create_refresh_token()
        await self.token_repo.insert_token_on_conflict(user.id, new_refresh_token)
        token = Token(access_token=new_acces_token, refresh_token=new_refresh_token)
        return token
    
    async def refresh(self, refresh_token: str):

        true_token = await self.token_repo.get_by_token(refresh_token)
        if not true_token:
            raise ValueError("Неверный refresh token")
        
        if datetime.now(timezone.utc) > true_token.expires_at:
            raise ValueError("Устаревший токен")
        
        new_acces_token = create_access_token(true_token.user_id)

        return Token(access_token=new_acces_token, refresh_token=true_token.refresh_token)
        
        
    
    async def logout(self, user: User):
        await self.token_repo.remove(user.id)


        
