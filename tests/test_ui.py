import allure
import pytest
from selenium.webdriver.chrome.webdriver import WebDriver

from config import (
    BASE_URL,
    TEST_MOVIE_UI_ID,
    TEST_SERIES_UI_ID,
    TEST_EPISODE_PARAMS
)
from pages.main_page import MainPage
from pages.movie_page import MoviePage
from pages.player_page import PlayerPage


# ---------------------------------------------------------------------------
# UI ТЕСТ 1: Добавление сериала в список «Буду смотреть» (Пункт 3)
# ---------------------------------------------------------------------------
@pytest.mark.ui
@allure.feature("Списки пользователей")
@allure.story("Добавление фильма в список 'Буду смотреть'")
def test_add_to_watchlist(authorized_driver: WebDriver, social_alias: str
                          ) -> None:
    # Инициализируем страницу карточки фильма
    movie_page = MoviePage(authorized_driver)

    # Выполняем переход на страницу и клик по кнопке
    # (метод возвращает классы ДО клика)
    initial_classes: str = (
        movie_page
        .open(BASE_URL, TEST_MOVIE_UI_ID, social_alias)
        .click_watchlist_button()
    )

    # Ожидаем автоматическую смену классов на интерфейсе и
    # фиксируем новое состояние
    updated_classes: str = (
        movie_page.wait_for_flag_class_to_change(initial_classes))

    # Финальное утверждение (Assertion)
    assert initial_classes != updated_classes, (
        f"Цвет флажка не изменился. "
        f"Класс до клика: '{initial_classes}', "
        f"класс после клика: '{updated_classes}'"
    )


# ---------------------------------------------------------------------------
# UI ТЕСТ 2: Выставление числовой оценки сериалу (Пункт 5)
# ---------------------------------------------------------------------------
@pytest.mark.ui
@allure.feature("Рейтинги и оценки")
@allure.story("Выставление числовой оценки сериалу на странице контента")
def test_rate_movie(authorized_driver: WebDriver, social_alias: str) -> None:
    # Инициализируем страницу карточки фильма
    movie_page = MoviePage(authorized_driver)

    # Сценарная цепочка: открываем, сбрасываем старую оценку (если есть),
    # наводим ховер и ставим 7
    movie_page.open(BASE_URL, TEST_MOVIE_UI_ID, social_alias)
    movie_page.clear_existing_rating_if_present()
    movie_page.hover_rating_block()
    movie_page.rate_with_digit_seven()

    # Финальное утверждение (Assertion): проверяем фиксацию оценки на UI
    assert movie_page.is_rating_seven_displayed() is True, (
        "Выставленная оценка '7' не отобразилась на интерфейсе!"
    )


# ---------------------------------------------------------------------------
# UI ТЕСТ 3: Поиск актера через выпадающий список поисковых подсказок (Пункт 8)
# ---------------------------------------------------------------------------
@pytest.mark.ui
@allure.feature("Каталог и поиск")
@allure.story("Поиск актера по имени и выбор из выпадающего списка подсказок")
def test_search_actor_by_name(authorized_driver: WebDriver) -> None:
    # Инициализируем главную страницу
    main_page = MainPage(authorized_driver)
    actor_name = "Киану Ривз"

    # Шаги взаимодействия с поисковой строкой
    main_page.open(BASE_URL)
    main_page.type_actor_name(actor_name)
    main_page.select_actor_from_suggestions()

    # Финальное утверждение (Assertion):
    # проверяем заголовок открывшейся страницы актера
    actual_header_text = main_page.get_actor_header_text()
    assert actor_name in actual_header_text, (
        f"Ожидалась страница Киану Ривза, "
        f"но открылся заголовок: '{actual_header_text}'"
    )


# ---------------------------------------------------------------------------
# UI ТЕСТ 4: Работа фильтров в каталоге по жанрам (Пункт 7)
# ---------------------------------------------------------------------------
@pytest.mark.ui
@allure.feature("Каталог и фильтры")
@allure.story("Фильтрация контента в каталоге по жанру 'Комедии'")
def test_filter_by_genre(authorized_driver: WebDriver) -> None:
    # Инициализируем главную страницу
    main_page = MainPage(authorized_driver)

    # Навигация по каталогу и применение фильтра
    main_page.open(BASE_URL)
    main_page.click_movies_section()
    main_page.open_genres_accordion()
    main_page.select_comedy_genre()

    # Финальное утверждение (Assertion):
    # проверяем появление активного тега фильтра
    assert main_page.is_comedy_genre_tag_displayed() is True, (
        "Активный тег жанра 'Комедии' не отображается в фильтре!"
    )


# ---------------------------------------------------------------------------
# UI ТЕСТ 5: Работа кнопки «Пропустить заставку» в плеере сериала (Пункт 14)
# ---------------------------------------------------------------------------
@pytest.mark.ui
@allure.feature("Видеоплеер")
@allure.story("Запуск видеопотока и нажатие кнопки пропуска интро")
def test_skip_intro(authorized_driver: WebDriver) -> None:
    # Инициализируем страницу видеоплеера
    player_page = PlayerPage(authorized_driver)

    # Открываем прямую ссылку на плеер серии и нажимаем Смотреть
    player_page.open(BASE_URL, TEST_SERIES_UI_ID, TEST_EPISODE_PARAMS)
    player_page.click_play_button()

    # Ждем инициализацию медиапотока (внутренний таймаут 35 секунд)
    assert player_page.wait_for_video_stream_to_start() is True, (
        "Интерактивный блок плеера не отрисовался на UI страницы"
    )

    # Подтверждаем успешный пропуск: кнопка должна полностью исчезнуть с экрана
    player_page.wait_for_skip_button_to_disappear()
