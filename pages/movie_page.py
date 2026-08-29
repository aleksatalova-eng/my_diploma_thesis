from typing import Final, Tuple
import allure
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains


class MoviePage:
    def __init__(self, driver: WebDriver) -> None:
        self.driver: WebDriver = driver
        self.wait: WebDriverWait = WebDriverWait(driver, 10)
        self.actions: ActionChains = ActionChains(driver)

        # --- Локаторы для Теста 1 (Буду смотреть) ---
        self._FLAG_ICON: Final[Tuple[str, str]] = (
            By.XPATH, "//span[contains(@class, 'style_icon__jE_ef')]"
        )
        self._ANCESTOR_BUTTON: Final[Tuple[str, str]] = (
            By.XPATH, "./ancestor::button"
        )

        # --- Локаторы для Теста 2 (Рейтинги и Оценки) ---
        self._RATING_CHIP_EXISTS: Final[Tuple[str, str]] = (
            By.XPATH, "//*[contains(@class, 'valuePositive') "
                      "or contains(@class, 'userRating') "
                      "or contains(@class, 'Vote')] | "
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
            "or contains(@class, 'userRating') "
            "or contains(@class, 'Vote')]//button[text()='7' or .='7'] | "
            "//div[@data-tid]//*[text()='7']"
        )

    # --- Общие методы ---
    def open(self, base_url: str, movie_id: str, social_alias: str
             ) -> "MoviePage":
        """Открывает страницу фильма или сериала."""
        target_page: Final[str] = (
            f"{base_url}/film/{movie_id}/?socialAlias={social_alias}")
        with allure.step(
            "Перейти на страницу контента в онлайн-кинотеатре: "
                f"{target_page}"):
            self.driver.get(target_page)
        return self

    # --- Методы для Теста 1 ---
    def click_watchlist_button(self) -> str:
        with allure.step("Нажать на кнопку-флажок 'Буду смотреть'"):
            flag_icon: WebElement = self.wait.until(
                EC.presence_of_element_located(self._FLAG_ICON))
            initial_classes: str = flag_icon.get_attribute("class") or ""
            watch_later_btn: WebElement = flag_icon.find_element(
                *self._ANCESTOR_BUTTON)
            self.driver.execute_script(
                "arguments[0].click();", watch_later_btn)
            return initial_classes

    def wait_for_flag_class_to_change(self, initial_classes: str) -> str:
        with allure.step("Проверить, что цвет флажка изменился "
                         "(проверка смены CSS-класса)"):
            flag_icon: WebElement = self.wait.until(
                EC.presence_of_element_located(self._FLAG_ICON))
            self.wait.until(
                lambda d: flag_icon.get_attribute("class") != initial_classes)
            return flag_icon.get_attribute("class") or ""

    # --- Методы для Теста 2 ---
    def clear_existing_rating_if_present(self) -> None:
        """ПРЕДУСЛОВИЕ: Проверяет и сбрасывает существующую оценку,
        если она была выставлена."""
        with allure.step(
                "ПРЕДУСЛОВИЕ: Проверить и сбросить существующую оценку, "
                "если она была выставлена ранее"):
            try:
                quick_wait = WebDriverWait(self.driver, 3)
                current_rating_chip = quick_wait.until(
                    EC.presence_of_element_located(self._RATING_CHIP_EXISTS)
                )

                if current_rating_chip.is_displayed():
                    with allure.step(
                            "Старая оценка обнаружена. "
                            "Вызываем меню удаления"):
                        self.driver.execute_script(
                            "arguments[0].click();", current_rating_chip)

                        delete_rating_btn = quick_wait.until(
                            EC.element_to_be_clickable(self._DELETE_RATING_BTN)
                        )
                        self.driver.execute_script(
                            "arguments[0].click();", delete_rating_btn)

                        # Ожидаем исчезновения старой оценки
                        # с более глубоким таймаутом
                        WebDriverWait(self.driver, 12).until(
                            EC.invisibility_of_element_located(
                                self._ANY_RATING_CHIP)
                        )
                        print(
                            "\n✅ [QA АВТОМАТИЗАЦИЯ]: Предыдущая оценка "
                            "успешно удалена.")
            except Exception:
                print(
                    "\n✅ [QA АВТОМАТИЗАЦИЯ]: Предыдущая оценка "
                    "не найдена, страница чистая.")

    def hover_rating_block(self) -> None:
        """Наводит курсор мыши на блок оценок для вызова панели выбора."""
        with allure.step(
                "Навести курсор на блок выставления оценки "
                "для раскрытия панели"):
            # Используем явное ожидание на 12 секунд, как в исходном тесте
            rating_block: WebElement = WebDriverWait(self.driver, 20).until(
                EC.presence_of_element_located(self._RATING_BLOCK)
            )
            self.actions.move_to_element(rating_block).perform()

    def rate_with_digit_seven(self) -> None:
        """Кликает по кнопке с оценкой '7' через JavaScript."""
        with allure.step("Выставить оценку '7' (нажать на кнопку с цифрой 7)"):
            digit_seven_btn: WebElement = WebDriverWait(self.driver, 12).until(
                EC.element_to_be_clickable(self._DIGIT_SEVEN_BTN)
            )
            self.driver.execute_script(
                "arguments[0].click();", digit_seven_btn)

    def is_rating_seven_displayed(self) -> bool:
        """Проверяет видимость выставленной семерки на UI."""
        with allure.step("Проверить, что оценка успешно зафиксировалась"):
            user_rating_chip = WebDriverWait(self.driver, 12).until(
                EC.visibility_of_element_located(self._USER_RATING_CHIP_SEVEN)
            )
            return user_rating_chip.is_displayed()
