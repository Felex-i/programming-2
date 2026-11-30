import logging
import functools
import requests

logger = logging.getLogger(__name__)
DEFAULT_URL = "https://www.cbr-xml-daily.ru/daily_json.js"


def log_errors(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except requests.RequestException as e:
            logger.error("Ошибка запроса к API: %s", e)
        except ValueError as e:
            logger.error("Ошибка разбора JSON: %s", e)
        except KeyError as e:
            logger.error("Отсутствует ключ в ответе: %s", e)
        return None
    return wrapper


@log_errors
def get_currencies(currency_codes, url=DEFAULT_URL):
    response = requests.get(url)
    response.raise_for_status()
    data = response.json()

    valute = data.get("Valute")
    if not valute:
        raise KeyError("Valute")

    result = {}
    for code in currency_codes:
        if code not in valute:
            logger.error("Валюты %s нет в словаре курсов", code)
            continue
        result[code] = valute[code]["Value"]
    return result or None