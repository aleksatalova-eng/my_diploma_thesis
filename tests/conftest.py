# Регистрируем фикстуры как плагины для pytest
pytest_plugins = [
    "tests.fixtures.base_fixtures",
    "tests.fixtures.api_fixtures",
    "tests.fixtures.ui_fixtures",
]
