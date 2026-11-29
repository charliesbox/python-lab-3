import json
from dataclasses import asdict

from .errors import (
    CorruptedFileError,
    DuplicateIdError,
    InvalidItemError,
    UnsupportedFormatVersionError,
)
from .models import Catalog, Route

FORMAT_VERSION = 1


def save_catalog(catalog: Catalog, path: str) -> None:
    items = []
    for route in catalog:
        items.append(asdict(route))

    document = {
        "format_version": FORMAT_VERSION,
        "items": items,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(document, f, indent=2, ensure_ascii=False)


def load_catalog(catalog: Catalog, path: str) -> None:
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise CorruptedFileError(f"Error while reading a file: {path}") from None

    # check file format and root keys
    expected_root_keys = {"format_version", "items"}
    if not isinstance(data, dict) or set(data) != expected_root_keys:
        raise CorruptedFileError(f"File corrupted: {path}")

    # check whether format version is supported
    if data["format_version"] != FORMAT_VERSION:
        raise UnsupportedFormatVersionError(
            f"Unsupported format version {data['format_version']} in file {path}"
        )

    # create a new catalog before overwriting the old one
    new_catalog = Catalog()
    try:
        for item in data["items"]:
            try:
                new_catalog.add(Route(**item))
            except (InvalidItemError, DuplicateIdError, TypeError):
                raise CorruptedFileError(f"Corrupted data in file {path}") from None
    except TypeError:
        raise CorruptedFileError(f"Invalid items list in file {path}") from None
    items = list(new_catalog)
    catalog.load_new_catalog(items)
