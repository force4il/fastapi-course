from fastapi import APIRouter, Body, Response

from src.exceptions import (
    UserAlreadyExistsException, 
    EmailNotRegisteredHTTPException, 
    IncorrectPasswordHTTPException,
    EmailNotRegisteredException,
    IncorrectPasswordException,
    UserEmailAlreadyExistsHTTPException
)
from src.api.dependecies import DBDep, UserIdDep
from src.schemas.users import UserRequestAdd
from src.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["Авторизация и аутенфикация"])


@router.post("/login", summary="аутентификация пользователя")
async def login_user(
    db: DBDep,
    response: Response,
    data: UserRequestAdd = Body(
        openapi_examples={
            "1": {
                "summary": "User1",
                "value": {
                    "email": "test20@gmail.com",
                    "password": "1234",
                    "first_name": "Denis",
                    "last_name": "Bogdanov",
                },
            },
            "2": {
                "summary": "User2",
                "value": {
                    "email": "realemail@yandex.ru",
                    "password": "querty",
                    "first_name": "BOris",
                    "last_name": "Britva",
                },
            },
        }
    ),
) -> dict:
    try:
        access_token = await AuthService(db).login_user(data)
    except EmailNotRegisteredException:
        raise EmailNotRegisteredHTTPException
    except IncorrectPasswordException:
        raise IncorrectPasswordHTTPException
    
    response.set_cookie("access_token", access_token)

    return {"access_token": access_token}


@router.post("/register", summary="регистрация пользователя")
async def register_user(
    db: DBDep,
    data: UserRequestAdd = Body(
        openapi_examples={
            "1": {
                "summary": "User1",
                "value": {
                    "email": "test20@gmail.com",
                    "password": "1234",
                    "first_name": "Denis",
                    "last_name": "Bogdanov",
                },
            },
            "2": {
                "summary": "User2",
                "value": {
                    "email": "realemail@yandex.ru",
                    "password": "querty",
                    "first_name": "BOris",
                    "last_name": "Britva",
                },
            },
        }
    ),
) -> dict:
    try:
        await AuthService(db).register_user(data)
    except UserAlreadyExistsException:
        raise UserEmailAlreadyExistsHTTPException

    return {"status": "OK"}


@router.post("/logout", summary="Выход из системы")
def logout_user(response: Response, user_id: UserIdDep) -> dict:
    response.delete_cookie("access_token")
    return {"status": "Успешный выход из системы"}


@router.get("/me", summary="получение данных о текущем пользователе")
async def get_me(db: DBDep, user_id: UserIdDep):
    return await AuthService(db).get_me(user_id)
