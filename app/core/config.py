from pydantic_settings import BaseSettings, SettingsConfigDict
from decimal import Decimal

class Settings(BaseSettings):
    DATABASE_URL: str 
    #jwt
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int

    #encrypting
    ALGORITHM: str

    #redis
    REDIS_URL: str 
    MIN_PRICE: Decimal = Decimal("10.00")

    model_config = SettingsConfigDict(env_file=".env")

    

settings = Settings()
