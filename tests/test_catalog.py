import json
from dataclasses import asdict, replace

import pytest

from library import Book, Catalog
from library.errors import (
    BookNotFoundError,
    DamagedFileError,
    DuplicateIdError,
    InvalidBookError,
    UnsupportedVersionError,
)


def test_valid_book():
    """Проверяет создание книги с допустимыми полями"""
    book = Book("item-7319", "Капитанская дочка", "Проза", 2020, "А. Пушкин", 192)
    assert book.item_id == "item-7319"
    assert book.pages == 192


@pytest.fixture
def book():
    """Создаёт книгу для тестов каталога"""
    return Book("b-2", "Дубровский", "Проза", 2021, "А. Пушкин", 128)


@pytest.mark.parametrize("field", ["item_id", "name", "category", "author"])
def test_blank_text(book, field):
    """Проверяет обработку пустых текстовых полей"""
    with pytest.raises(InvalidBookError):
        replace(book, **{field: " "})


@pytest.mark.parametrize("changes", [{"year": 0}, {"pages": -1}, {"year": "2020"}, {"pages": True}])
def test_invalid_number(book, changes):
    """Проверяет обработку неверного года и количества страниц"""
    with pytest.raises(InvalidBookError):
        replace(book, **changes)


def test_add_get_remove(book):
    """Проверяет добавление, получение и удаление книги"""
    catalog = Catalog()
    catalog.add(book)
    assert catalog.get("b-2") == book
    assert "b-2" in catalog
    assert len(catalog) == 1

    catalog.remove("b-2")
    assert "b-2" not in catalog
    assert len(catalog) == 0


def test_missing_book():
    """Проверяет ошибки при обращении к отсутствующей книге"""
    catalog = Catalog()
    with pytest.raises(BookNotFoundError):
        catalog.get("unknown")
    with pytest.raises(BookNotFoundError):
        catalog.remove("unknown")


def test_duplicate_id(book):
    """Проверяет, что повторный ID вызывает ошибку и сохраняет прежнюю книгу"""
    catalog = Catalog()
    catalog.add(book)
    with pytest.raises(DuplicateIdError):
        catalog.add(replace(book, name="Другая книга"))
    assert catalog.get("b-2") == book


def test_search(book):
    """Проверяет поиск и независимость списков с результатами от каталога"""
    catalog = Catalog()
    catalog.add(book)
    catalog.add(Book("b-1", "Полтава", "Поэма", 2022, "А. Пушкин", 80))
    by_name = catalog.find_by_name("ДУБРОВ")
    by_category = catalog.find_by_category("Проза")
    assert by_name == [book]
    assert by_category == [book]
    by_name.clear()
    by_category.clear()
    assert len(catalog) == 2


def test_iteration_order(book):
    """Проверяет порядок перебора книг после удаления и повторного добавления"""
    catalog = Catalog()
    other = replace(book, item_id="b-1")
    catalog.add(book)
    catalog.add(other)
    assert list(catalog) == [book, other]
    catalog.remove(book.item_id)
    catalog.add(book)
    assert list(catalog) == [other, book]


def test_json_round_trip(book, tmp_path):
    """Сравнивает книги и их порядок до сохранения и после загрузки"""
    path = tmp_path / "books.json"
    catalog = Catalog()
    catalog.add(book)
    catalog.add(replace(book, item_id="b-1"))
    catalog.save(path)
    assert json.loads(path.read_text(encoding="utf-8"))["format_version"] == 1

    loaded = Catalog()
    loaded.load(path)
    assert list(loaded) == list(catalog)


@pytest.mark.parametrize("text", [
    "{",
    '{"format_version": 1, "books": [], "extra": NaN}',
    '{"format_version": ' + "9" * 5000,
])
def test_damaged_json(book, tmp_path, text):
    """Проверяет сохранность каталога при ошибке разбора JSON"""
    catalog = Catalog()
    catalog.add(book)
    path = tmp_path / "books.json"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(DamagedFileError):
        catalog.load(path)
    assert list(catalog) == [book]


def test_unknown_version(tmp_path):
    """Проверяет обработку неизвестной версии формата"""
    path = tmp_path / "books.json"
    path.write_text('{"format_version": 2, "books": []}', encoding="utf-8")
    with pytest.raises(UnsupportedVersionError):
        Catalog().load(path)


def test_failed_load_preserves_catalog(book, tmp_path):
    """Проверяет сохранность каталога при ошибке в записи о книге"""
    catalog = Catalog()
    catalog.add(book)
    other = asdict(replace(book, item_id="b-1"))
    path = tmp_path / "books.json"
    data = {"format_version": 1, "books": [other, {}]}
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(DamagedFileError):
        catalog.load(path)
    assert list(catalog) == [book]
