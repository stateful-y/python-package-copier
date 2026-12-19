"""Summarise tables."""

from demo.io import read_rows


def count_rows(path):
    """Return the number of lines in the file."""
    return len(read_rows(path))
