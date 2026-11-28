import pytest

from src.errors import DuplicateIdError, InvalidItemError, ItemNotFoundError
from src.models import Catalog, Route


@pytest.fixture
def route():
    return Route("item-7319", "Route 7", "bus", 1998, 12.5, 20)


@pytest.fixture
def catalog():
    catalog = Catalog()
    return catalog


def test_add_and_get(catalog, route):
    catalog.add(route)
    assert catalog.get("item-7319") is route


def test_duplicate(catalog, route):
    catalog.add(route)
    with pytest.raises(DuplicateIdError):
        catalog.add(route)


def test_missing_id_get(catalog, route):
    catalog.add(route)
    with pytest.raises(ItemNotFoundError):
        catalog.get("lololo")


def test_missing_id_remove(catalog, route):
    catalog.add(route)
    with pytest.raises(ItemNotFoundError):
        catalog.remove("lololo")


def test_remove(catalog, route):
    catalog.add(route)
    assert len(catalog) == 1
    catalog.remove("item-7319")
    assert len(catalog) == 0
    assert "item-7319" not in catalog


def test_invalid_route(catalog):
    with pytest.raises(InvalidItemError):
        catalog.add("huh.")
