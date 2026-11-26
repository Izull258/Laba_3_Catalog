import json
from collections.abc import Iterator
from dataclasses import asdict
from pathlib import Path

from .book import Book
from .errors import (
    BookNotFoundError,
    DamagedFileError,
    DuplicateIdError,
    InvalidBookError,
    UnsupportedVersionError,
)


def _reject_constant(value: str) -> None:
    """Сообщает об ошибке при чтении NaN или бесконечности из JSON"""
    raise DamagedFileError(f"Недопустимое значение в JSON: {value}")


class Catalog:
    def __init__(self) -> None:
        """Создаёт пустой каталог"""
        self._books: dict[str, Book] = {}

    def add(self, item: Book) -> None:
        """Добавляет книгу с уникальным ID"""
        if not isinstance(item, Book):
            raise InvalidBookError("В каталог можно добавить только книгу")
        if item.item_id in self._books:
            raise DuplicateIdError(f"ID уже занят: {item.item_id}")
        self._books[item.item_id] = item

    def get(self, item_id: str) -> Book:
        """Возвращает книгу по ID"""
        if item_id not in self._books:
            raise BookNotFoundError(f"Книга не найдена: {item_id}")
        return self._books[item_id]

    def remove(self, item_id: str) -> None:
        """Удаляет книгу по ID"""
        if item_id not in self._books:
            raise BookNotFoundError(f"Книга не найдена: {item_id}")
        del self._books[item_id]

    def find_by_category(self, category: str) -> list[Book]:
        """Возвращает список книг указанной категории"""
        return [book for book in self if book.category == category]

    def find_by_name(self, query: str) -> list[Book]:
        """Ищет книги по части названия без учёта регистра"""
        query = query.casefold()
        return [book for book in self if query in book.name.casefold()]

    def __len__(self) -> int:
        """Возвращает количество книг в каталоге"""
        return len(self._books)

    def __iter__(self) -> Iterator[Book]:
        """Возвращает итератор по книгам в порядке добавления"""
        return iter(self._books.values())

    def __contains__(self, item_id: str) -> bool:
        """Проверяет, есть ли в каталоге книга с таким ID"""
        return item_id in self._books

    def save(self, path: str | Path) -> None:
        """Сохраняет каталог в файл JSON"""
        data = {"format_version": 1, "books": [asdict(book) for book in self]}
        Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def load(self, path: str | Path) -> None:
        """Загружает каталог из JSON после проверки всех записей"""
        try:
            text = Path(path).read_text(encoding="utf-8")
            data = json.loads(text, parse_constant=_reject_constant)
        except (ValueError, RecursionError) as error:
            raise DamagedFileError("Не удалось прочитать JSON") from error

        if not isinstance(data, dict) or type(data.get("format_version")) is not int:
            raise DamagedFileError("В файле должна быть указана целочисленная версия")
        if data["format_version"] != 1:
            raise UnsupportedVersionError(f"Неизвестная версия: {data['format_version']}")
        if not isinstance(data.get("books"), list):
            raise DamagedFileError("В файле должен быть список книг")

        loaded = Catalog()
        try:
            for record in data["books"]:
                loaded.add(Book(**record))
        except (TypeError, InvalidBookError, DuplicateIdError) as error:
            raise DamagedFileError("Некорректная запись в списке книг") from error
        self._books = loaded._books
