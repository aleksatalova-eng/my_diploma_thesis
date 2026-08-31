import pytest
from tests.api.movie_api import MovieApi


@pytest.fixture(scope="session")
def movie_api(http_session, base_url):
    """Инициализирует и возвращает объект с методами Movie API"""
    return MovieApi(session=http_session, base_url=base_url)
