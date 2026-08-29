from typing import Final, Tuple
import allure
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains


class PlayerPage:
    def __init__(self, driver: WebDriver) -> None:
        self.driver: WebDriver = driver
        self.wait: WebDriverWait = WebDriverWait(driver, 10)

        # Локаторы элементов плеера
        self._PLAY_BTN: Final[Tuple[str, str]] = (
            By.CSS_SELECTOR,
            "a[data-test-id='Watch'], "
            "button[data-test-id='Watch']"
        )
        self._VIDEO_ELEMENT: Final[Tuple[str, str]] = (
            By.CSS_SELECTOR, "div[class*='interactiveBlock']"
        )
        self._SKIP_BTN: Final[Tuple[str, str]] = (
            By.CSS_SELECTOR,
            "[data-tid='SkipButtonGroup'] button[class*='orange']"
        )

    def open(self, base_url: str, series_id: str, episode_params: str
             ) -> "PlayerPage":
        """Открывает страницу серии с параметрами эпизода."""
        target_page: Final[str] = (
            f"{base_url}/series/{series_id}/?{episode_params}")
        with allure.step(f"Открыть страницу сериала: {target_page}"):
            self.driver.get(target_page)
        return self

    def click_play_button(self) -> None:
        """Нажимает на оранжевую кнопку запуска плеера через JS."""
        with allure.step(
                "Нажать на оранжевую кнопку запуска плеера "
                "('Продолжить просмотр' / 'Смотреть')"):
            play_btn: WebElement = self.wait.until(
                EC.element_to_be_clickable(self._PLAY_BTN))
            self.driver.execute_script("arguments[0].click();", play_btn)

    def wait_for_video_stream_to_start(self) -> bool:
        """Ожидает инициализации медиапотока (таймаут 35 секунд)."""
        with allure.step(
                "Дождаться инициализации медиапотока и "
                "начала воспроизведения серии"):
            video_wait = WebDriverWait(self.driver, 35)
            video_element: WebElement = video_wait.until(
                EC.presence_of_element_located(self._VIDEO_ELEMENT))
            return video_element.is_displayed()

    def click_skip_intro_button(self) -> WebElement:
        """Ожидает появление интерактивной кнопки 'Пропустить' и нажимает её,
        используя каскадную стратегию кликов."""
        with allure.step(
                "Ожидать автоматического появления "
                "интерактивной кнопки 'Пропустить' и нажать ее"):
            player_wait = WebDriverWait(self.driver, 45)
            skip_btn: WebElement = player_wait.until(
                EC.element_to_be_clickable(self._SKIP_BTN))

            # Эмуляция человеческого нажатия для срабатывания React-событий
            try:
                # Шаг 1: Аппаратный клик через OS ActionChains
                ActionChains(self.driver).move_to_element(
                    skip_btn).click().perform()
            except Exception:
                try:
                    # Шаг 2: Стандартный API-клик WebDriver
                    skip_btn.click()
                except Exception:
                    # Шаг 3: Экстремальный клик через инжект JavaScript
                    self.driver.execute_script(
                        "arguments[0].click();", skip_btn)

            return skip_btn

    def wait_for_skip_button_to_disappear(self, skip_btn: WebElement) -> None:
        """Ожидает полного исчезновения кнопки
        с экрана для подтверждения пропуска."""
        with allure.step(
                "Проверить, что заставка успешно пропущена и кнопка исчезла"):
            self.wait.until(EC.invisibility_of_element(skip_btn))
