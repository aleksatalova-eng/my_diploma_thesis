import logging
from typing import Final, Tuple
import allure
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

logger = logging.getLogger("QA_Automation")


class MoviePage:
    def __init__(self, driver: WebDriver) -> None:
        self.driver: WebDriver = driver
        self.wait: WebDriverWait = WebDriverWait(driver, 15)
        self.actions: ActionChains = ActionChains(driver)

        # Технические локаторы скрыты внутри класса
        self._FLAG_ICON: Final[Tuple[str, str]] = (
            By.XPATH, "//span[contains(@class, 'style_icon__jE_ef')]"
        )
        self._ANCESTOR_BUTTON: Final[Tuple[str, str]] = (
            By.XPATH, "./ancestor::button"
        )
        self._RATING_CHIP_EXISTS: Final[Tuple[str, str]] = (
            By.XPATH,
            "//*[contains(@class, 'valuePositive') "
            "or contains(@class, 'userRating') or contains(@class, 'Vote')] | "
            "//div[@data-tid]//*[text()='7']"
        )
        self._DELETE_RATING_BTN: Final[Tuple[str, str]] = (
            By.XPATH,
            "//span[@data-testid='kp-ui-kit.MenuItem.text' "
            "and text()='Удалить оценку']"
        )
        self._ANY_RATING_CHIP: Final[Tuple[str, str]] = (
            By.XPATH,
            "//*[contains(@class, 'valuePositive') "
            "or contains(@class, 'userRating')]"
        )
        self._RATING_BLOCK: Final[Tuple[str, str]] = (
            By.XPATH,
            "//*[contains(text(), 'Оценить')]/ancestor::div | "
            "//div[contains(@class, 'rating') or contains(@class, 'Vote')]"
        )
        self._DIGIT_SEVEN_BTN: Final[Tuple[str, str]] = (
            By.XPATH,
            "//button[text()='7' or .= '7'] | "
            "//div[contains(@class, 'vote')]//span[text()='7']"
        )
        self._USER_RATING_CHIP_SEVEN: Final[Tuple[str, str]] = (
            By.XPATH,
            "//*[contains(@class, 'valuePositive') "
            "or contains(@class, 'userRating') or contains(@class, 'Vote')]"
            "//button[text()='7' or .='7'] | //div[@data-tid]//*[text()='7']"
        )

    def open(self, base_url: str, movie_id: str, social_alias: str
             ) -> "MoviePage":
        """Открывает страницу фильма."""
        target_page: Final[str] = (
            f"{base_url}/film/{movie_id}/?socialAlias={social_alias}")
        with allure.step(f"Перейти на страницу контента: {target_page}"):
            self.driver.get(target_page)
        return self

    def click_watchlist_button(self) -> str:
        """Нажимает на флажок 'Буду смотреть' "
        "и возвращает его изначальный CSS-класс."""
        with allure.step("Нажать на кнопку-флажок 'Буду смотреть'"):
            flag_icon: WebElement = self.wait.until(
                EC.presence_of_element_located(self._FLAG_ICON)
            )
            initial_classes: str = flag_icon.get_attribute("class") or ""
            watch_later_btn: WebElement = (
                flag_icon.find_element(*self._ANCESTOR_BUTTON))
            self.driver.execute_script(
                "arguments[0].click();", watch_later_btn)
            return initial_classes

    def wait_for_flag_class_to_change(self, initial_classes: str) -> str:
        """Ожидает изменения CSS-класса флажка"
        "и возвращает обновленный класс."""
        with allure.step(
                "Проверить, что цвет флажка изменился (сменился CSS-класс)"):
            flag_icon: WebElement = self.wait.until(
                EC.presence_of_element_located(self._FLAG_ICON)
            )
            self.wait.until(
                lambda d: flag_icon.get_attribute("class") != initial_classes)
            return flag_icon.get_attribute("class") or ""

    def clear_existing_rating_if_present(self) -> "MoviePage":
        """Предусловие: Сбрасывает старую оценку, если она была выставлена."""
        with allure.step(
                "ПРЕДУСЛОВИЕ: Проверить и сбросить существующую оценку"):
            try:
                quick_wait = WebDriverWait(self.driver, 3)
                current_rating_chip = quick_wait.until(
                    EC.presence_of_element_located(self._RATING_CHIP_EXISTS)
                )
                if current_rating_chip.is_displayed():
                    self.driver.execute_script(
                        "arguments[0].click();", current_rating_chip)
                    delete_rating_btn = quick_wait.until(
                        EC.element_to_be_clickable(self._DELETE_RATING_BTN)
                    )
                    self.driver.execute_script(
                        "arguments[0].click();", delete_rating_btn)
                    self.wait.until(
                        EC.invisibility_of_element_located(
                            self._ANY_RATING_CHIP))
                    logger.info("Предыдущая оценка успешно удалена.")
            except Exception:
                logger.info("Предыдущая оценка не найдена, страница чистая.")
        return self

    def hover_rating_block(self) -> "MoviePage":
        """Наводит курсор мыши на блок оценок."""
        with allure.step(
                "Навести курсор на блок выставления оценки "
                "для раскрытия панели"):
            rating_block: WebElement = self.wait.until(
                EC.presence_of_element_located(self._RATING_BLOCK)
            )
            self.actions.move_to_element(rating_block).perform()
        return self

    def rate_with_digit_seven(self) -> "MoviePage":
        """Выставляет оценку '7'."""
        with allure.step("Выставить оценку '7' (нажать на кнопку с цифрой 7)"):
            digit_seven_btn: WebElement = self.wait.until(
                EC.element_to_be_clickable(self._DIGIT_SEVEN_BTN)
            )
            self.driver.execute_script(
                "arguments[0].click();", digit_seven_btn)
        return self

    def is_rating_seven_displayed(self) -> bool:
        """Проверяет, зафиксировалась ли оценка '7' на UI."""
        with allure.step("Проверить, что оценка '7' успешно зафиксировалась"):
            user_rating_chip = self.wait.until(
                EC.visibility_of_element_located(self._USER_RATING_CHIP_SEVEN)
            )
            return user_rating_chip.is_displayed()
