import datetime
from collections.abc import Iterator
from dataclasses import dataclass

from .errors import DuplicateIdError, InvalidItemError, ItemNotFoundError

CATEGORIES = {"bus", "tram", "metro", "train"}


@dataclass
class Route:
    id: str
    name: str
    category: str
    year: int
    length_km: float
    stops_count: int

    def __post_init__(self) -> None:
        # id, name and category must NOT be empty strings
        for attr_to_check in ["id", "name", "category"]:
            attr = getattr(self, attr_to_check)
            if not isinstance(attr, str) or not attr.strip():
                raise InvalidItemError(f"Invalid item {attr_to_check}: {attr}")

        if self.category not in CATEGORIES:
            raise InvalidItemError(f"Unsupported transport category: {self.category}")

        # check whether year and stops_count are integers
        for attr_to_check in ["year", "stops_count"]:
            attr = getattr(self, attr_to_check)
            if not isinstance(attr, int):
                raise InvalidItemError(f"Invalid {attr_to_check}: {attr}")

        if not 1900 <= self.year <= datetime.date.today().year:
            raise InvalidItemError(f"Invalid year: {self.year}")

        if not 2 <= self.stops_count < 100:
            raise InvalidItemError(f"Invalid stops amount: {self.stops_count}")

        if not isinstance(self.length_km, float | int) or self.length_km <= 0:
            raise InvalidItemError(f"Invalid route length: {self.length_km}")


class Catalog:
    def __init__(self) -> None:
        self.items: dict[str, Route] = {}

    def add(self, item: Route) -> None:
        if not isinstance(item, Route):
            raise InvalidItemError(f"Expected Route, but got {type(item).__name__}")

        if item.id in self.items:
            raise DuplicateIdError(f"Route with id {item.id} already exists")

        self.items[item.id] = item

    def get(self, item_id: str) -> Route:
        try:
            return self.items[item_id]
        except KeyError:
            raise ItemNotFoundError(
                f"There's no item with such id: {item_id}"
            ) from None

    def remove(self, item_id: str) -> None:
        try:
            self.items.pop(item_id)
        except KeyError:
            raise ItemNotFoundError(
                f"There's no item with such id: {item_id}"
            ) from None

    def __len__(self) -> int:
        return len(self.items)

    def __contains__(self, item_id: str) -> bool:
        return item_id in self.items

    def __iter__(self) -> Iterator:
        """
        this yields the Routes, not ids.
        the order is the same as the Routes were added into the catalog
        """
        return iter(list(self.items.values()))

    def find_by_category(self, item_category: str) -> list[Route]:
        answer = []
        for route in self.items.values():
            if route.category == item_category:
                answer.append(route)
        return answer

    def find_by_name(self, item_name: str) -> list[Route]:
        answer = []
        query = item_name.casefold()
        for route in self.items.values():
            if query in route.name.casefold():
                answer.append(route)
        return answer

    def load_new_catalog(self, routes: list[Route]) -> None:
        self.items = {route.id: route for route in routes}
