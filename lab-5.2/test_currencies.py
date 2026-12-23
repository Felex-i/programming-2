import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import Mock, patch

import requests

from currencies import (
    DEFAULT_URL,
    REQUEST_TIMEOUT,
    console_logging,
    get_currencies,
)


class ResponseStub:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        pass

    def json(self):
        return self.payload


class TestGetCurrencies(unittest.TestCase):
    def test_selected_currencies(self):
        payload = {
            "Valute": {
                "USD": {"Value": 90.5},
                "EUR": {"Value": 99.25},
                "JPY": {"Value": 58.0},
            }
        }
        buffer = StringIO()

        with patch("currencies.requests.get",
                   return_value=ResponseStub(payload)) as get:
            with redirect_stdout(buffer):
                with console_logging():
                    result = get_currencies(["USD", "EUR"])

        self.assertEqual(result, {"USD": 90.5, "EUR": 99.25})
        self.assertEqual(buffer.getvalue(), "")
        get.assert_called_once_with(DEFAULT_URL, timeout=REQUEST_TIMEOUT)

    def test_empty_currency_list(self):
        payload = {"Valute": {"USD": {"Value": 90.5}}}
        buffer = StringIO()

        with patch("currencies.requests.get",
                   return_value=ResponseStub(payload)) as get:
            with redirect_stdout(buffer):
                with console_logging():
                    result = get_currencies([])

        self.assertEqual(result, {})
        self.assertEqual(buffer.getvalue(), "")
        get.assert_called_once_with(DEFAULT_URL, timeout=REQUEST_TIMEOUT)

    def test_missing_rates(self):
        buffer = StringIO()

        with patch("currencies.requests.get",
                   return_value=ResponseStub({})):
            with redirect_stdout(buffer):
                with console_logging():
                    result = get_currencies(["USD"])

        self.assertIsNone(result)
        lines = buffer.getvalue().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertIn("В ответе нет курсов валют", lines[0])

    def test_missing_currency(self):
        payload = {"Valute": {"USD": {"Value": 90.5}}}
        buffer = StringIO()

        with patch("currencies.requests.get",
                   return_value=ResponseStub(payload)):
            with redirect_stdout(buffer):
                with console_logging():
                    result = get_currencies(["USD", "XYZ"])

        self.assertIsNone(result)
        lines = buffer.getvalue().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertIn("Валюта XYZ не найдена", lines[0])

    def test_timeout(self):
        url = "https://example.invalid/rates"
        buffer = StringIO()

        with patch("currencies.requests.get",
                   side_effect=requests.exceptions.Timeout("timeout")) as get:
            with redirect_stdout(buffer):
                with console_logging():
                    result = get_currencies(["USD"], url=url)

        get.assert_called_once_with(url, timeout=REQUEST_TIMEOUT)
        self.assertIsNone(result)
        lines = buffer.getvalue().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertIn("Ошибка запроса", lines[0])

    def test_http_error(self):
        response = Mock(spec=["raise_for_status", "json"])
        response.raise_for_status.side_effect = requests.exceptions.HTTPError("503")
        buffer = StringIO()

        with patch("currencies.requests.get", return_value=response):
            with redirect_stdout(buffer):
                with console_logging():
                    result = get_currencies(["USD"])

        response.raise_for_status.assert_called_once_with()
        response.json.assert_not_called()
        self.assertIsNone(result)
        lines = buffer.getvalue().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertIn("Ошибка запроса", lines[0])

    def test_invalid_rate(self):
        payload = {"Valute": {"USD": {"Value": "90.5"}}}
        buffer = StringIO()

        with patch("currencies.requests.get",
                   return_value=ResponseStub(payload)):
            with redirect_stdout(buffer):
                with console_logging():
                    result = get_currencies(["USD"])

        self.assertIsNone(result)
        lines = buffer.getvalue().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertIn("ERROR", lines[0])
        self.assertIn("USD", lines[0])
        self.assertIn("должен быть числом", lines[0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
