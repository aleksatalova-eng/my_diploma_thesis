import os
from typing import Final
from dotenv import load_dotenv

# Загружаем переменные из .env с принудительной перезаписью старого кэша памяти
load_dotenv(override=True)

# Базовые параметры хостов
BASE_URL: Final[str] = os.getenv("BASE_URL", "https://kinopoisk.ru").strip()
AUTH_START_URL: Final[str] = os.getenv(
    "AUTH_START_URL", "https://kinopoisk.ru").strip()

# Данные учетной записи (телефон/пароль)
TEST_USER_LOGIN: Final[str] = os.getenv("TEST_USER_LOGIN", "").strip()
TEST_USER_PASSWORD: Final[str] = os.getenv("TEST_USER_PASSWORD", "").strip()

# Идентификаторы контента для UI и API
TEST_MOVIE_UI_ID: Final[str] = os.getenv("TEST_MOVIE_UI_ID", "996611").strip()
TEST_SERIES_UI_ID: Final[str] = os.getenv(
    "TEST_SERIES_UI_ID", "841677").strip()
TEST_EPISODE_PARAMS: Final[str] = os.getenv(
    "TEST_EPISODE_PARAMS", "4f7f9deeb4f8a5a1a9f05beb61c3280d").strip()
