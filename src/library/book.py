from dataclasses import dataclass

from .errors import InvalidBookError


@dataclass(frozen=True)
class Book:
    item_id: str
    name: str
    category: str
    year: int
    author: str
    pages: int

    def __post_init__(self) -> None:
        """Проверяет поля книги при создании"""
        for field in ("item_id", "name", "category", "author"):
            value = getattr(self, field)
            if not isinstance(value, str) or not value.strip():
                raise InvalidBookError(f"Поле {field} должно содержать текст")

        if type(self.year) is not int or self.year < 1:
            raise InvalidBookError("Год должен быть положительным целым числом")
        if type(self.pages) is not int or self.pages < 1:
            raise InvalidBookError("Количество страниц должно быть положительным целым числом")
