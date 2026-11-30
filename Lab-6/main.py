import sys
import logging
from get_currencies import get_currencies

logging.basicConfig(
    level=logging.ERROR,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)

if __name__ == "__main__":
    print("Запрашиваем курсы валют...")
    rates = get_currencies(["USD", "EUR", "CNY"])
    
    if rates:
        print("Успешно получены курсы:", rates)
    else:
        print("Произошла ошибка, проверьте логи выше")