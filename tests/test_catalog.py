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


@pytest.fixture
def sample_catalog():
    catalog = Catalog()
    catalog.add(Route("item-7319", "Route 7", "bus", 1998, 12.5, 20))
    catalog.add(Route("item-7320", "Route 35", "bus", 2001, 14.7, 26))
    catalog.add(Route("item-7321", "Train 17", "train", 1987, 871.213, 92))
    return catalog


def test_category_search(sample_catalog):
    assert [r.id for r in sample_catalog.find_by_category("bus")] == [
        "item-7319",
        "item-7320",
    ]
    assert [r.id for r in sample_catalog.find_by_category("train")] == ["item-7321"]
    assert [r.id for r in sample_catalog.find_by_category("metro")] == []


def test_name_search(sample_catalog):
    # exact match
    assert [r.id for r in sample_catalog.find_by_name("Route 7")] == ["item-7319"]
    # case-insensitive
    assert [r.id for r in sample_catalog.find_by_name("route")] == [
        "item-7319",
        "item-7320",
    ]
    assert [r.id for r in sample_catalog.find_by_name("ROUTE 35")] == ["item-7320"]
    assert [r.id for r in sample_catalog.find_by_name("train")] == ["item-7321"]
    # empty list
    assert sample_catalog.find_by_name("whatever") == []


def test_iteration_order(sample_catalog):
    assert [r.id for r in sample_catalog] == ["item-7319", "item-7320", "item-7321"]
