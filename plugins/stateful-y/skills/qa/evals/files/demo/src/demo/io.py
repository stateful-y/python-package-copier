"""Read tables."""


def read_rows(path):
    """Return the lines of the file."""
    with open(path, encoding="utf-8") as handle:
        return handle.read().splitlines()
