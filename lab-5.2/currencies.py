from __future__ import annotations

import logging
import sys
from contextlib import contextmanager
from functools import wraps

import requests

DEFAULT_URL = "https://www.cbr-xml-daily.ru/daily_json.js"
REQUEST_TIMEOUT = 5

logger = logging.getLogger(__name__)


class RatesDataError(Exception):
    pass


class CurrencyNotFoundError(Exception):
    pass


class InvalidRateError(Exception):
    pass


def log_errors(write_message):
    def decorate(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except requests.exceptions.RequestException as exc:
                write_message(f"Ошибка запроса: {exc}")
                return None
            except (RatesDataError, CurrencyNotFoundError, InvalidRateError) as exc:
                write_message(str(exc))
                return None

        return wrapper

    return decorate


@contextmanager
def console_logging(stream=None):
    if stream is None:
        stream = sys.stdout

    handler = logging.StreamHandler(stream)
    handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))

    old_level = logger.level
    old_propagate = logger.propagate

    logger.setLevel(logging.ERROR)
    logger.propagate = False
    logger.addHandler(handler)

    try:
        yield
    finally:
        logger.removeHandler(handler)
        handler.close()
        logger.setLevel(old_level)
        logger.propagate = old_propagate


@log_errors(logger.error)
def get_currencies(
    currency_codes: list[str],
    url: str = DEFAULT_URL,
) -> dict[str, int | float] | None:
    response = requests.get(url, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    data = response.json()

    if not isinstance(data, dict):
        raise RatesDataError("В ответе нет курсов валют")

    rates = data.get("Valute")
    if not isinstance(rates, dict) or not rates:
        raise RatesDataError("В ответе нет курсов валют")

    result: dict[str, int | float] = {}

    for code in currency_codes:
        if code not in rates:
            raise CurrencyNotFoundError(f"Валюта {code} не найдена")

        entry = rates[code]
        if not isinstance(entry, dict) or "Value" not in entry:
            raise RatesDataError(f"Нет курса для валюты {code}")

        value = entry["Value"]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise InvalidRateError(f"Курс валюты {code} должен быть числом")

        result[code] = value

    return result
