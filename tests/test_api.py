import pytest
import allure
from tests.data.test_data import MovieTestData


@pytest.mark.api
@allure.feature("Фильмы (Movie API)")
@allure.story("Поиск фильмов")
@allure.title("Успешный поиск фильма по части названия")
def test_search_movie_by_title(movie_api):
    """Тест проверяет поиск фильма по строковому запросу (v1.5)"""
    response = movie_api.search_movies(query=MovieTestData.SEARCH_QUERY)

    with allure.step("Проверка статус-кода ответа"):
        assert response.status_code == 200, (
            f"Неверный статус код: {response.status_code}")

    with allure.step("Проверка структуры JSON и данных фильма"):
        data = response.json()
        assert "docs" in data, "В ответе отсутствует поле 'docs'"
        assert len(data["docs"]) == 1, (
            f"Ожидался 1 фильм, получено: {len(data['docs'])}")

        movie = data["docs"][0]

        movie_name = movie.get("name") or ""
        movie_alt = movie.get("alternativeName") or ""
        keyword = MovieTestData.EXPECTED_SEARCH_KEYWORD
        assert (keyword in movie_name or keyword in movie_alt), (
                f"Название фильма '{movie_name}' или '{movie_alt}' "
                f"не содержит '{keyword}'")


@pytest.mark.api
@allure.feature("Фильмы (Movie API)")
@allure.story("Получение по ID")
@allure.title("Успешное получение детальной информации о фильме по его ID")
def test_get_movie_by_id(movie_api):
    """Тест проверяет запрос информации о конкретном фильме по ID (v1.5)"""
    target_id = MovieTestData.TARGET_MOVIE_ID
    response = movie_api.get_movie_by_id(movie_id=target_id)

    with allure.step("Проверка статус-кода ответа"):
        assert response.status_code == 200, (
            f"Неверный статус код: {response.status_code}")

    with allure.step("Проверка соответствия ID фильма в ответе"):
        data = response.json()
        assert data.get("id") == target_id, (
            f"ID фильма в ответе ({data.get('id')}) "
            f"не совпадает с запрашиваемым")
        assert "name" in data, "В ответе отсутствует название фильма"


@pytest.mark.api
@allure.feature("Фильмы (Movie API)")
@allure.story("Фильтрация фильмов")
@allure.title("Получение списка фильмов с фильтрацией по жанру и году")
def test_get_movies_with_filter(movie_api):
    """Тест проверяет корректность работы фильтров по жанру и году (v1.5)"""
    response = movie_api.get_movies_by_filters(
        genre=MovieTestData.FILTER_GENRE,
        year=MovieTestData.FILTER_YEAR
    )

    with allure.step("Проверка статус-кода ответа"):
        assert response.status_code == 200, (
            f"Неверный статус код: {response.status_code}")

    with allure.step(
            "Проверка соответствия полученных данных примененным фильтрам"):
        data = response.json()
        assert "docs" in data, "В ответе отсутствует поле 'docs'"

        if len(data["docs"]) > 0:
            first_movie = data["docs"][0]
            actual_year = str(first_movie.get("year", ""))
            expected_year = str(MovieTestData.FILTER_YEAR)

            assert actual_year == expected_year, (
                f"Год фильма '{actual_year} ' не равен '{expected_year}'")

            genres = [g.get('name')
                      for g in first_movie.get('genres', [])
                      if 'name' in g]
            assert MovieTestData.FILTER_GENRE in genres, (
                f"В жанрах фильма {genres} "
                f"отсутствует '{MovieTestData.FILTER_GENRE}'")


@pytest.mark.api
@allure.feature("Каталог фильмов")
@allure.story("Сортировка в каталоге")
@allure.title("Работа сортировки результатов поиска (по рейтингу)")
def test_get_movies_with_sorting_by_rating(movie_api):
    """Тест проверяет сортировку фильмов
    по рейтингу Кинопоиска (Сценарий №8)"""
    response = movie_api.get_movies_with_sorting(
        sort_field=MovieTestData.SORT_FIELD_RATING,
        sort_type=MovieTestData.SORT_TYPE_DESC
    )
    with allure.step("Проверка успешного статус-кода ответа"):
        assert response.status_code == 200, (
            f"Неверный статус код: {response.status_code}")
    with allure.step("Проверка корректности сортировки элементов"):
        data = response.json()
        assert "docs" in data, "В ответе отсутствует массив результатов 'docs'"
        movies = data["docs"]
        if len(movies) > 1:
            first_rating = movies[0].get("rating", {}).get("kp", 0)
            second_rating = movies[1].get("rating", {}).get("kp", 0)
            assert first_rating >= second_rating, (
                f"Нарушен порядок сортировки: рейтинг первого "
                f"({first_rating}) меньше второго ({second_rating})")


@pytest.mark.api
@allure.feature("Плеер и стриминг")
@allure.story("Дорожки озвучки")
@allure.title("Проверка доступности дорожек озвучки и студий для фильма")
def test_check_available_audio_studios(movie_api):
    """Тест проверяет наличие информации о доступных
    студиях озвучки/дубляжа в карточке фильма (Сценарий №11)"""
    response = movie_api.get_movie_studios_and_audio(
        movie_id=MovieTestData.AUDIO_MOVIE_ID)

    with allure.step("Проверка успешного статус-кода ответа"):
        assert response.status_code == 200, (
            f"Неверный статус код: {response.status_code}")

    with allure.step(
            "Проверка наличия блоков с информацией о студиях "
            "или доступности просмотра"):
        data = response.json()
        # Проверяем, что в схеме присутствуют поля,
        # отвечающие за дистрибуцию/студии
        # (в структурах Кинопоиска это блоки 'studios' или 'watchability')
        assert "id" in data, "Некорректный JSON ответа"
        assert "studios" in data or "watchability" in data, (
            "В ответе API отсутствуют блоки 'studios' или 'watchability', "
            "необходимые для переключения озвучки в плеере")
