import logging
import sys
import requests
from unittest.mock import patch, Mock

from get_currencies import get_currencies

DATA = {"Valute": {"USD": {"Value": 90.5}, "EUR": {"Value": 98.3}}}


def make_resp(json_data=None, exc=None):
    r = Mock()
    r.raise_for_status.side_effect = exc
    r.json.return_value = json_data
    return patch("get_currencies.requests.get", return_value=r)


def test_keys_and_values():
    with make_resp(DATA):
        assert get_currencies(["USD", "EUR"]) == {"USD": 90.5, "EUR": 98.3}


def test_network_error(caplog):
    with make_resp(DATA, exc=requests.ConnectionError("x")):
        with caplog.at_level(logging.ERROR):
            assert get_currencies(["USD"]) is None
    assert "Ошибка запроса" in caplog.text


def test_missing_valute(caplog):
    with make_resp({"Valute": {}}):
        with caplog.at_level(logging.ERROR):
            assert get_currencies(["USD"]) is None
    assert "Valute" in caplog.text


def test_missing_currency_skips(caplog):
    with make_resp(DATA):
        with caplog.at_level(logging.ERROR):
            assert get_currencies(["USD", "GBP"]) == {"USD": 90.5}
    assert "GBP" in caplog.text


def test_log_to_stdout(capsys):
    lg = logging.getLogger("get_currencies")
    h = logging.StreamHandler(sys.stdout)
    lg.addHandler(h)
    lg.setLevel(logging.ERROR)
    try:
        with make_resp({"Valute": {}}):
            get_currencies(["USD"])
    finally:
        lg.removeHandler(h)
    assert "Valute" in capsys.readouterr().out