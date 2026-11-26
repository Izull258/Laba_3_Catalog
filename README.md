# Лабораторная работа №3. Каталог библиотечных книг

Каталог позволяет добавлять и удалять книги, находить их по ID, категории или части названия. Поиск по названию работает без учёта регистра. Каталог можно сохранить в JSON и загрузить при следующем запуске.

У каждой книги есть строковый ID, название, категория, год издания, автор и количество страниц.

## Установка и проверка

Для Python 3.10 и новее. В терминале macOS или Linux откройте папку с этим README и выполните команды.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install pytest
PYTHONPATH=src python -m pytest -q
```

## Пример

В папке проекта запустите `PYTHONPATH=src python` и введите команды.

```python
from library import Book, Catalog

catalog = Catalog()
book = Book("b-1", "Дубровский", "Проза", 2021, "А. Пушкин", 128)
catalog.add(book)
print(catalog.get("b-1").name)
print(catalog.find_by_name("ДУБРОВ")[0].author)
catalog.save("books.json")

loaded = Catalog()
loaded.load("books.json")
print(len(loaded))
```

## Как устроен каталог

В `src/library/book.py` описана карточка книги. При создании проверяются обязательные поля. В `src/library/catalog.py` книги хранятся в словаре по ID. При переборе они идут в порядке добавления. При загрузке программа сначала собирает временный каталог и заменяет старый, только когда прочитаны все книги.

Типы ошибок описаны в `src/library/errors.py`. В `tests/test_catalog.py` есть примеры обычных операций и ошибок.
