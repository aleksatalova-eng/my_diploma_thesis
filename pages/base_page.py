from abc import ABC, abstractmethod
from typing import Tuple
from selenium.webdriver.chrome.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class BasePage(ABC):
    """Абстрактный базовый класс для всех Page Objects."""

    def __init__(self, driver: WebDriver) -> None:
        self.driver: WebDriver = driver
        # Стандартное ожидание 10 сек
        self.wait: WebDriverWait = WebDriverWait(driver, 10)
        self.actions: ActionChains = ActionChains(driver)

    @abstractmethod
    def open(self, *args, **kwargs) -> "BasePage":
        """Каждая страница должна реализовывать свой метод открытия URL."""
        pass

    # --- Общие хелперы для скрытия технических деталей Selenium ---

    def _wait_present(self, locator: Tuple[str, str], timeout: int = 10
                      ) -> WebElement:
        """Ожидает присутствия элемента в DOM-дереве."""
        if timeout == 10:
            return self.wait.until(EC.presence_of_element_located(locator))
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located(locator))

    def _wait_visible(self, locator: Tuple[str, str], timeout: int = 10
                      ) -> WebElement:
        """Ожидает, что элемент станет видимым на UI."""
        if timeout == 10:
            return self.wait.until(EC.visibility_of_element_located(locator))
        return WebDriverWait(self.driver, timeout).until(
            EC.visibility_of_element_located(locator))

    def _wait_clickable(self, locator: Tuple[str, str], timeout: int = 10
                        ) -> WebElement:
        """Ожидает, что элемент станет доступен для клика."""
        if timeout == 10:
            return self.wait.until(EC.element_to_be_clickable(locator))
        return WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable(locator))

    def _wait_invisible(self, locator: Tuple[str, str], timeout: int = 10
                        ) -> bool:
        """Ожидает исчезновения элемента с экрана."""
        if timeout == 10:
            return bool(self.wait.until(
                EC.invisibility_of_element_located(locator)))
        return bool(WebDriverWait(self.driver, timeout).until(
            EC.invisibility_of_element_located(locator)))

    def _js_click(self, element: WebElement) -> None:
        """Выполняет нативный клик через JavaScript."""
        self.driver.execute_script("arguments[0].click();", element)
