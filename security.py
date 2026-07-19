from datetime import datetime, timezone, timedelta
from typing import Literal
from uuid import uuid4
import hashlib
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from bson import ObjectId

from database import users_collection
import jwt
from cryptography.fernet import Fernet, InvalidToken
from passlib.context import CryptContext

from config import settings
security = HTTPBearer()

password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return password_context.hash(password)


def utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def verify_password(password: str, hashed_password: str) -> bool:
    return password_context.verify(password, hashed_password)


def create_jwt_token(
        user_id: str,
        token_type: Literal["access", "refresh"],
        expires_delta: timedelta,
        session_id: str,
) -> str:
    expiry = utc_now() + expires_delta
    payload = {
        "sub": user_id,
        "token": token_type,
        "exp": expiry,
        "iat": utc_now(),
        "jti": str(uuid4()),
        "session_id": session_id,
    }

    plain_jwt = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )
    encrypted_jwt = Fernet(settings.FERNET_KEY).encrypt(plain_jwt.encode()).decode()
    return encrypted_jwt


def decrypt_and_decode_token(encrypted_token: str) -> dict:
    try:
        decrypted_jwt = Fernet(settings.FERNET_KEY).decrypt(encrypted_token.encode()).decode()
        payload = jwt.decode(
            decrypted_jwt,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            options={"verify_exp": True},
        )
        return payload
    except InvalidToken as e:
        raise ValueError("Invalid or expired token")
    except jwt.DecodeError as e:
        raise ValueError("Invalid token format")
    except jwt.ExpiredSignatureError as e:
        raise ValueError("Token has expired")
    except Exception as e:
        raise ValueError("An error occurred while decoding the token")
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
):
    print(credentials)
    try:
        # Extract token from Authorization header
        token = credentials.credentials

        # Decode JWT
        payload = decrypt_and_decode_token(token)

        # Get user_id from JWT payload
        user_id = payload["sub"]

        # Find user in MongoDB
        user = await users_collection.find_one(
            {
                "_id": ObjectId(user_id)
            }
        )

        if not user:
            raise HTTPException(
                status_code=401,
                detail="User not found"
            )

        return user


    except Exception as e:

        print("AUTH ERROR:", repr(e))

        raise HTTPException(

            status_code=401,

            detail=str(e)

        )