"""Splitters."""


class KFold:
    """Split rows into consecutive folds."""

    def __init__(self, n_splits=5):
        self.n_splits = n_splits


def check_cv(cv=5):
    """Return a splitter for an integer, or the splitter it was given."""
    if isinstance(cv, int):
        if cv < 2:
            raise ValueError(f"cv must be at least 2, got {cv}")
        return KFold(n_splits=cv)
    if not hasattr(cv, "n_splits"):
        raise TypeError(f"cv must be an integer or a splitter, got {type(cv).__name__}")
    return cv
