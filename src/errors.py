class CatalogError(Exception):
    """Common catalog error."""


class InvalidItemError(CatalogError):
    """Invalid item."""


class DuplicateIdError(CatalogError):
    """This ID already exists."""


class ItemNotFoundError(CatalogError):
    """This item doesn't seem to exist."""


class UnsupportedFormatVersionError(CatalogError):
    """Unsupported format."""


class CorruptedFileError(CatalogError):
    """Corrupted file."""
