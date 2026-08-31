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
        # Ожидание загрузки видео
        self.video_wait: WebDriverWait = WebDriverWait(driver, 35)
        # Ожидание триггеров интро
        self.player_wait: WebDriverWait = WebDriverWait(driver, 45)
        self.actions: ActionChains = ActionChains(driver)

        self._PLAY_BTN: Final[Tuple[str, str]] = (
            By.CSS_SELECTOR,
            "a[data-test-id='Watch'],"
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
        """Открывает страницу серии."""
        target_page: Final[str] = (
            f"{base_url}/series/{series_id}/?{episode_params}")
        with allure.step(f"Открыть страницу сериала: {target_page}"):
            self.driver.get(target_page)
        return self

    def click_play_button(self) -> "PlayerPage":
        """Запускает плеер."""
        with allure.step("Нажать на кнопку запуска плеера"):
            play_btn: WebElement = self.wait.until(
                EC.element_to_be_clickable(self._PLAY_BTN))
            self.driver.execute_script("arguments[0].click();", play_btn)
        return self

    def wait_for_video_stream_to_start(self) -> bool:
        """Ожидает появление интерактивного блока плеера."""
        with allure.step(
                "Дождаться инициализации медиапотока и начала воспроизведения"
                ):
            video_element: WebElement = self.video_wait.until(
                EC.presence_of_element_located(self._VIDEO_ELEMENT)
            )
            return video_element.is_displayed()

    def click_skip_intro_button(self) -> "PlayerPage":
        """Выполняет каскадный клик по кнопке пропусков."""
        with allure.step(
                "Ожидать автоматического появления "
                "интерактивной кнопки 'Пропустить' и нажать ее"):
            skip_btn: WebElement = self.player_wait.until(
                EC.element_to_be_clickable(self._SKIP_BTN))
            try:
                self.actions.move_to_element(skip_btn).click().perform()
            except Exception:
                try:
                    skip_btn.click()
                except Exception:
                    self.driver.execute_script(
                        "arguments[0].click();", skip_btn)
        return self

    def wait_for_skip_button_to_disappear(self) -> None:
        """Ожидает исчезновение кнопки."""
        with allure.step(
                "Проверить, что заставка успешно пропущена и кнопка исчезла"):
            # ИСПРАВЛЕНО: передается локатор self._SKIP_BTN вместо WebElement
            self.player_wait.until(
                EC.invisibility_of_element_located(self._SKIP_BTN))
