from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    MONGO_URL: str = "mongodb://host.docker.internal:27017"

    DB_NAME: str = "job_appl_db"

    JWT_SECRET_KEY: str = "a25208a9b00a5c440b2633f42120248afe9ac44915258659da0e3a3e503da9ce"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    MAX_SESSIONS_PER_USER: int = 3

    TOKEN_EXPIRATION_KEY: str = "token_expiration"
    FERNET_KEY: str="A1AEEHpCranmhruPWhSx_kAnxii3P1w8AOeRR4f5c_U="
    class Config:
        env_file = ".env"

settings = Settings()