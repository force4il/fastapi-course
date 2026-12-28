from datetime import UTC, datetime, timedelta

import jwt
from passlib.context import CryptContext

from src.exceptions import (
    IncorrectTokenException, 
    EmailNotRegisteredException, 
    IncorrectPasswordException,
    ObjectAlreadyExistsException,
    UserAlreadyExistsException
)
from src.services.base import BaseService
from src.config import settings
from src.schemas.users import UserWithHashPass, UserRequestAdd, UserAdd


class AuthService(BaseService):
    pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")
    ACCESS_TOKEN_EXPIRE_MINUTES = 30

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return self.pwd_context.verify(plain_password, hashed_password)

    def create_access_token(self, data: dict) -> str:
        to_encode = data.copy()
        expire = datetime.now(UTC) + timedelta(minutes=self.ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(
            to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
        )

        return encoded_jwt

    def hash_password(self, password: str) -> str:
        return self.pwd_context.hash(password)

    def decode_token(self, token: str) -> dict:
        try:
            return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        except jwt.exceptions.DecodeError:
            raise IncorrectTokenException

    async def login_user(
            self,
            data: UserRequestAdd 
    ) -> str:
        user: UserWithHashPass = await self.db.users.get_user_with_hashed_pass(email=data.email)

        if user is None:
            raise EmailNotRegisteredException
        if not AuthService().verify_password(data.password, user.hashed_password):
            raise IncorrectPasswordException

        access_token: str = self.create_access_token({"user_id": user.id})

        return access_token

    async def register_user(
            self,
            data: UserRequestAdd 
    ) -> None:
        hashed_password = self.hash_password(data.password)
        hashed_user_data = UserAdd(
            email=data.email,
            hashed_password=hashed_password,
            first_name=data.first_name,
            last_name=data.last_name,
        )

        try:
            await self.db.users.add(hashed_user_data)
            await self.db.commit()
        except ObjectAlreadyExistsException:
            raise UserAlreadyExistsException

    async def get_me(self, user_id):
        return await self.db.users.get_one_or_none(id=user_id)