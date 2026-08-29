import os
import pytest
import requests
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

BASE_URL = "https://api.poiskkino.dev"


@pytest.fixture(scope="session")
def base_url():
    """Возвращает базовый URL API"""
    return BASE_URL


@pytest.fixture(scope="session")
def http_session():
    """Создает и настраивает HTTP-сессию с авторизацией"""

    token = os.getenv("API_KEY")

    if not token:
        raise ValueError(
            "Ошибка: Переменная окружения API_KEY не найдена."
            "Проверьте файл .env")

    session = requests.Session()
    session.headers.update({
        "x-api-key": token,
        "Accept": "application/json"
    })
    yield session
    session.close()
