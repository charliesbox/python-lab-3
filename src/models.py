import datetime
from dataclasses import dataclass

from .errors import InvalidItemError

CATEGORIES = {"bus", "tram", "metro", "train"}


@dataclass
class Route:
    type: str
    name: str
    category: str
    year: int
    length_km: float
    stops_count: int

    def __post_init__(self) -> None:
        # id, name and category are must NOT be empty strings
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
