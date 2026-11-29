import json

import pytest

from src.errors import CorruptedFileError, UnsupportedFormatVersionError
from src.models import Catalog, Route
from src.storage import FORMAT_VERSION, load_catalog, save_catalog

GOOD_ITEM = {
    "id": "item-1",
    "name": "Route 1",
    "category": "bus",
    "year": 2000,
    "length_km": 10.0,
    "stops_count": 10,
}


@pytest.fixture
def sample_catalog():
    catalog = Catalog()
    catalog.add(Route("item-7319", "Route 7", "bus", 1998, 12.5, 20))
    catalog.add(Route("item-7320", "Route 35", "bus", 2001, 14.7, 26))
    catalog.add(Route("item-7321", "Train 17", "train", 1987, 871.213, 92))
    return catalog


def write_document(path, document):
    path.write_text(json.dumps(document), encoding="utf-8")


def ids(catalog):
    return [route.id for route in catalog]


def test_round_trip(sample_catalog, tmp_path):
    path = tmp_path / "catalog.json"
    save_catalog(sample_catalog, path)

    loaded = Catalog()
    load_catalog(loaded, path)

    assert list(loaded) == list(sample_catalog)


def test_round_trip_empty_catalog(tmp_path):
    path = tmp_path / "catalog.json"
    save_catalog(Catalog(), path)

    loaded = Catalog()
    load_catalog(loaded, path)

    assert len(loaded) == 0


def test_saved_file_has_format_version(sample_catalog, tmp_path):
    path = tmp_path / "catalog.json"
    save_catalog(sample_catalog, path)

    document = json.loads(path.read_text(encoding="utf-8"))
    assert document["format_version"] == FORMAT_VERSION


def test_load_replaces_existing_content(sample_catalog, tmp_path):
    path = tmp_path / "catalog.json"
    write_document(path, {"format_version": FORMAT_VERSION, "items": [GOOD_ITEM]})

    load_catalog(sample_catalog, path)

    assert ids(sample_catalog) == ["item-1"]


@pytest.mark.parametrize(
    "content",
    [
        "{ not json",  # broken JSON
        "",  # empty file
        "[]",  # not an object
        '"text"',  # not an object
        '{"format_version": 1}',  # no items key
        '{"items": []}',  # no format_version key
    ],
)
def test_corrupted_json(tmp_path, content):
    path = tmp_path / "bad.json"
    path.write_text(content, encoding="utf-8")

    with pytest.raises(CorruptedFileError):
        load_catalog(Catalog(), path)


def test_not_utf8_file(tmp_path):
    path = tmp_path / "bad.json"
    path.write_bytes(b"\xff\xfe\x00")

    with pytest.raises(CorruptedFileError):
        load_catalog(Catalog(), path)


def test_items_is_not_a_list(tmp_path):
    path = tmp_path / "bad.json"
    write_document(path, {"format_version": FORMAT_VERSION, "items": 5})

    with pytest.raises(CorruptedFileError):
        load_catalog(Catalog(), path)


@pytest.mark.parametrize("version", [999, 0, "1", None])
def test_unsupported_version(tmp_path, version):
    path = tmp_path / "catalog.json"
    write_document(path, {"format_version": version, "items": []})

    with pytest.raises(UnsupportedFormatVersionError):
        load_catalog(Catalog(), path)


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_catalog(Catalog(), tmp_path / "nope.json")


@pytest.mark.parametrize(
    "bad_item",
    [
        {**GOOD_ITEM, "id": "item-2", "year": 3026},  # invalid value
        {**GOOD_ITEM, "id": "item-2", "extra": 1},  # extra field
        {"id": "item-2"},  # missing fields
        "not a dict",
        GOOD_ITEM,  # duplicate id
    ],
)
def test_bad_item_is_corrupted_file(tmp_path, bad_item):
    path = tmp_path / "bad.json"
    write_document(
        path, {"format_version": FORMAT_VERSION, "items": [GOOD_ITEM, bad_item]}
    )

    with pytest.raises(CorruptedFileError):
        load_catalog(Catalog(), path)


def test_failed_load_does_not_change_catalog(sample_catalog, tmp_path):
    before = list(sample_catalog)
    path = tmp_path / "bad.json"
    bad_item = {**GOOD_ITEM, "id": "item-2", "year": 3026}
    write_document(
        path, {"format_version": FORMAT_VERSION, "items": [GOOD_ITEM, bad_item]}
    )

    with pytest.raises(CorruptedFileError):
        load_catalog(sample_catalog, path)

    assert list(sample_catalog) == before
    assert "item-1" not in sample_catalog
