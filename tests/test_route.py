import pytest

from src.errors import InvalidItemError
from src.models import Route


def make_route(**overrides) -> Route:
    fields = {
        "id": "item-7319",
        "name": "Route 7",
        "category": "bus",
        "year": 1998,
        "length_km": 12.5,
        "stops_count": 20,
    }
    fields.update(overrides)
    return Route(**fields)


def test_valid_route():
    route = make_route()
    assert route.id == "item-7319"


@pytest.mark.parametrize("bad_id", ["", "   ", 7319, None])
def test_invalid_id(bad_id):
    with pytest.raises(InvalidItemError):
        make_route(id=bad_id)


def test_numeric_looking_string_id_is_valid():
    assert make_route(id="7319").id == "7319"


@pytest.mark.parametrize("bad_name", ["", "   ", 123, None])
def test_invalid_name(bad_name):
    with pytest.raises(InvalidItemError):
        make_route(name=bad_name)


@pytest.mark.parametrize("bad_category", ["UNKNOWN", "BUS", "", None])
def test_invalid_category(bad_category):
    with pytest.raises(InvalidItemError):
        make_route(category=bad_category)


@pytest.mark.parametrize("bad_year", [3026, 1799, "1998", None])
def test_invalid_year(bad_year):
    with pytest.raises(InvalidItemError):
        make_route(year=bad_year)


@pytest.mark.parametrize("bad_length", [0, -7.213, "12.5", None])
def test_invalid_length(bad_length):
    with pytest.raises(InvalidItemError):
        make_route(length_km=bad_length)


@pytest.mark.parametrize("bad_stops", [0, -3, 1, 7.12, 192, "20", None])
def test_invalid_stops_count(bad_stops):
    with pytest.raises(InvalidItemError):
        make_route(stops_count=bad_stops)
