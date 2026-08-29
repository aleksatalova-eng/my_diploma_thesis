import allure
import json


class MovieApi:
    """Класс, описывающий методы взаимодействия с Movie API (v1.5)"""
    def __init__(self, session, base_url: str):
        self.session = session
        self.base_url = base_url

    def _get(self, endpoint: str, params=None):
        """Внутренний вспомогательный метод для отправки и
        логирования GET-запросов"""
        full_url = f"{self.base_url}{endpoint}"

        with allure.step(f"GET {endpoint}"):
            if params:
                allure.attach(
                    json.dumps(params, ensure_ascii=False, indent=2),
                    name="Query Parameters",
                    attachment_type=allure.attachment_type.JSON)

            response = self.session.get(full_url, params=params)

            allure.attach(
                f"Status Code: {response.status_code}",
                name="Response Status",
                attachment_type=allure.attachment_type.TEXT)
            try:
                allure.attach(
                    json.dumps(response.json(), ensure_ascii=False, indent=2),
                    name="Response Body",
                    attachment_type=allure.attachment_type.JSON)
            except ValueError:
                allure.attach(response.text, name="Response Body (Raw)",
                              attachment_type=allure.attachment_type.TEXT)

            return response

    def search_movies(self, query: str, page: int = 1, limit: int = 1):
        """Поиск фильма по названию"""
        params = {"query": query, "page": page, "limit": limit}
        return self._get("/v1.5/movie", params=params)

    def get_movie_by_id(self, movie_id: int):
        """Получение информации о фильме по его ID"""
        return self._get(f"/v1.5/movie/{movie_id}")

    def get_movies_by_filters(self, genre: str, year: int):
        """Получение списка фильмов с фильтрацией по жанру и году"""
        params = {"genres.name": genre, "year": year}
        return self._get("/v1.5/movie", params=params)

    def get_movies_with_sorting(
            self, sort_field: str, sort_type: str, limit: int = 5):
        """Сценарий №8: Получение списка фильмов с применением сортировки"""
        params = {
            "sortField": sort_field,
            "sortType": sort_type,
            "limit": limit
        }
        return self._get("/v1.5/movie", params=params)

    # МЕТОД ПО СЦЕНАРИЮ №11: Дорожки озвучки / Студии
    def get_movie_studios_and_audio(self, movie_id: int):
        """Сценарий №11: Получение детальной информации о фильме
        для проверки доступных студий/дорожек"""
        return self._get(f"/v1.5/movie/{movie_id}")
