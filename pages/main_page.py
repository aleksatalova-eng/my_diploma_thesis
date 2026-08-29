from typing import Final, Tuple
import allure
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class MainPage:
    def __init__(self, driver: WebDriver) -> None:
        self.driver: WebDriver = driver
        self.wait: WebDriverWait = WebDriverWait(driver, 10)

        # --- Локаторы из Теста 3 (Поиск) ---
        self._SEARCH_INPUT: Final[Tuple[str, str]] = (
            By.CSS_SELECTOR,
            "input[placeholder*='Фильмы'], input[name='kp_query'], "
            "input[data-tid='search-input'], input[type='search']"
        )
        self._SUGGESTED_ACTOR_LINK: Final[Tuple[str, str]] = (
            By.XPATH, "//*[contains(text(), 'Киану Ривз')]"
        )
        self._ACTOR_NAME_HEADER: Final[Tuple[str, str]] = (
            By.XPATH,
            "//h1 | //*[contains(@class, 'title') "
            "and contains(text(), 'Киану Ривз')]"
        )

        # --- Локаторы из Теста 4 (Фильтры) ---
        self._MOVIES_SECTION_LINK: Final[Tuple[str, str]] = (
            By.CSS_SELECTOR, "a[href*='/lists/categories/movies/']"
        )
        self._GENRES_ACCORDION_TOGGLE: Final[Tuple[str, str]] = (
            By.XPATH, "//a[text()='Жанры']"
        )
        self._COMEDY_OPTION: Final[Tuple[str, str]] = (
            By.XPATH, "//*[text()='Комедии']"
        )
        self._ACTIVE_GENRE_TAG: Final[Tuple[str, str]] = (
            By.XPATH,
            "//span[contains(@class, 'selectedItem') "
            "and text()='Комедии']"
        )

    def open(self, base_url: str) -> "MainPage":
        """Открыть главную страницу онлайн-кинотеатра."""
        with allure.step(
                f"Открыть главную страницу онлайн-кинотеатра: {base_url}"):
            self.driver.get(base_url)
        return self

    # --- Методы для Теста 3 (Поиск) ---
    def type_actor_name(self, actor_name: str) -> None:
        with allure.step(
                f"Ввести имя актера '{actor_name}' "
                "в активное поле ввода в шапке сайта"):
            search_input: WebElement = self.wait.until(
                EC.visibility_of_element_located(self._SEARCH_INPUT))
            search_input.click()
            search_input.clear()
            search_input.send_keys(actor_name)

    def select_actor_from_suggestions(self) -> None:
        with allure.step(
                "Из динамического выпадающего списка "
                "поисковых подсказок выбрать актера"):
            suggested_actor_link: WebElement = self.wait.until(
                EC.element_to_be_clickable(self._SUGGESTED_ACTOR_LINK))
            self.driver.execute_script(
                "arguments[0].click();", suggested_actor_link)

    def get_actor_header_text(self) -> str:
        with allure.step(
                "Проверить, что после клика по подсказке "
                "страница с информацией об актере успешно открылась"):
            actor_name_header: WebElement = self.wait.until(
                EC.visibility_of_element_located(self._ACTOR_NAME_HEADER))
            return actor_name_header.text

    # --- Методы для Теста 4 (Фильтры) ---
    def click_movies_section(self) -> None:
        """Переходит в раздел 'Фильмы' через клик в меню."""
        with allure.step("В развернувшемся списке выбрать слово 'Фильмы'"):
            movies_section_link: WebElement = self.wait.until(
                EC.element_to_be_clickable(self._MOVIES_SECTION_LINK))
            self.driver.execute_script(
                "arguments[0].click();", movies_section_link)

    def open_genres_accordion(self) -> None:
        """Нажимает на пункт 'Жанры' для раскрытия списка аккордеона."""
        with allure.step(
                "Нажать на появившийся пункт 'Жанры' для раскрытия списка"):
            genres_accordion_toggle: WebElement = self.wait.until(
                EC.element_to_be_clickable(self._GENRES_ACCORDION_TOGGLE))
            self.driver.execute_script(
                "arguments[0].click();", genres_accordion_toggle)

    def select_comedy_genre(self) -> None:
        """Выбирает жанр 'Комедии' из раскрывшегося списка."""
        with allure.step("Из раскрывшегося списка жанров выбрать 'Комедии'"):
            comedy_option: WebElement = self.wait.until(
                EC.element_to_be_clickable(self._COMEDY_OPTION))
            self.driver.execute_script("arguments[0].click();", comedy_option)

    def is_comedy_genre_tag_displayed(self) -> bool:
        """Проверяет отображение активного UI-тега
        выбранного жанра 'Комедии'."""
        with allure.step(
                "Проверить отображение active UI тега "
                "выбранного жанра 'Комедии'"):
            active_genre_tag: WebElement = self.wait.until(
                EC.visibility_of_element_located(self._ACTIVE_GENRE_TAG))
            return active_genre_tag.is_displayed()
