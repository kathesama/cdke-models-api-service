"""Resolve only unambiguous titles in the frozen public CKAN catalog."""

from collections import Counter
import unicodedata


def _title(value):
    return " ".join(unicodedata.normalize("NFC", value).casefold().split())


def unambiguous_title_lookup(catalog):
    counts = Counter(_title(row["title"]) for row in catalog)
    return {_title(row["title"]): row["name"] for row in catalog
            if counts[_title(row["title"])] == 1}
