class MovieTestData:
    # Данные для теста поиска по названию
    SEARCH_QUERY = "Демон"
    EXPECTED_SEARCH_KEYWORD = "Согласовано"

    # Данные для теста получения фильма по ID
    TARGET_MOVIE_ID = 910473

    # Данные для теста фильтрации
    FILTER_GENRE = "аниме"
    FILTER_YEAR = "2013"

    # Данные для сценария №8 (Сортировка)
    SORT_FIELD_RATING = "rating.kp"
    SORT_TYPE_DESC = "-1"

    # ДАННЫЕ ДЛЯ СЦЕНАРИЯ №11 (Дорожки озвучки / Студии)
    AUDIO_MOVIE_ID = 258687
    EXPECTED_STUDIO = " can be empty or specific string if known "
