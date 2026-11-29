# Transport Routes Catalog

## Project Description

A small Python package that keeps an in-memory catalog of transport routes (bus, tram, metro, train).
- `Route` - a validated entity: an invalid route cannot even be created.
- `Catalog` - a collection of routes with fast lookup by ID, search by category and by name, and a documented iteration order.
- `save_catalog` / `load_catalog` - saving the catalog to a JSON file and loading it back. A damaged file never changes the existing catalog.


## Project Structure
```
src/
    errors.py       — custom exceptions
    models.py       — Route dataclass and Catalog
    storage.py      — save_catalog() and load_catalog()
tests/
    conftest.py     — shared fixtures
    test_models.py
    test_catalog.py
    test_storage.py
pyproject.toml      — ruff and pytest settings
.pre-commit-config.yaml
```

## Route

Every route has six fields:

| Field | Description |
|-------|-------------|
| `id` | unique non-empty string, e.g. `item-7319` |
| `name` | non-empty string, e.g. `Route 7` |
| `category` | one of `bus`, `tram`, `metro`, `train` (lower case) |
| `year` | integer, year of opening, from 1900 to the current year |
| `length_km` | number greater than 0 |
| `stops_count` | integer from 2 to 99 |

The rules are checked in `Route.__post_init__`. If any of them is broken, `InvalidItemError` is raised and no object is created.

## Catalog

| Method | Description |
|--------|-------------|
| `add(item)` | adds a `Route`; raises `InvalidItemError` for a non-`Route` and `DuplicateIdError` for an existing ID |
| `get(item_id)` | returns the route; raises `ItemNotFoundError` if there is none |
| `remove(item_id)` | removes the route; raises `ItemNotFoundError` if there is none |
| `find_by_category(category)` | list of routes with exactly this category |
| `find_by_name(query)` | list of routes whose name contains the query, case-insensitive |
| `len(catalog)` | number of routes |
| `item_id in catalog` | whether a route with this ID exists |
| `for route in catalog` | iterates over routes |

**Iteration order.** Routes are stored in a `dict` keyed by ID, so lookup by ID is a dictionary lookup. Iteration, and the results of both searches, follow insertion order: routes come in the order they were added. The order is deterministic.

The search methods always return a new list, so changing the result never changes the catalog. Iteration works on a snapshot, so the catalog can be changed while looping over it.

## JSON Format

```json
{
  "format_version": 1,
  "items": [
    {
      "id": "item-7319",
      "name": "Route 7",
      "category": "bus",
      "year": 1998,
      "length_km": 12.5,
      "stops_count": 20
    }
  ]
}
```

| Key | Meaning |
|-----|---------|
| `format_version` | version of the file format, currently `1` |
| `items` | list of routes in catalog order |

### You either load everything, or nothing

`load_catalog(catalog, path)` works in this order:
1. Read the file and parse JSON.
2. Check the root keys and the format version.
3. Build all routes in a temporary catalog.
4. Only if everything is valid, replace the content of the given catalog in one step.

If any step fails, the existing catalog stays exactly as it was.

## Error handling

All errors are custom exceptions that inherit from `CatalogError`:

```
CatalogError
├── InvalidItemError               — invalid route
├── DuplicateIdError               — ID already exists
├── ItemNotFoundError              — no route with this ID
├── UnsupportedFormatVersionError  — unknown format_version in a file
└── CorruptedFileError             — broken JSON or invalid file content
```

A file that does not exist raises the standard `FileNotFoundError`.

### Design decisions
- **Categories are case-sensitive.** `bus` is valid, `BUS` is not.
- **Category search is exact**, name search is a case-insensitive substring search.
- **Nothing found is not an error.** Both searches return an empty list.
- **Strict root.** A file must contain exactly the keys `format_version` and `items`; otherwise it is considered corrupted.
- **Any bad route corrupts the file.** An invalid value, an extra or missing field, or a duplicate ID in `items` raises `CorruptedFileError`.
- **Loading replaces content.** Routes that were in the catalog before a successful load are removed.

## Testing

The tests cover valid and invalid routes, adding, getting and removing, duplicate IDs, search by category and name, iteration order, a JSON round trip, broken JSON, an unknown format version, and the fact that a failed load does not change the catalog.

```bash
python -m pytest
ruff check .
```

## Installation and Usage

### Clone the repository to your machine
```bash
git clone github.com/charliesbox/python-lab-3.git
cd python-lab-3
```

### Set up the virtual environment and dependencies
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pytest ruff pre-commit
pre-commit install
```

### Usage
```python
from src.models import Catalog, Route
from src.storage import load_catalog, save_catalog

catalog = Catalog()
catalog.add(Route("item-7319", "Route 7", "bus", 1998, 12.5, 20))

catalog.find_by_category("bus")  # [Route(...)]
catalog.find_by_name("route")  # case-insensitive

save_catalog(catalog, "catalog.json")

restored = Catalog()
load_catalog(restored, "catalog.json")
```
