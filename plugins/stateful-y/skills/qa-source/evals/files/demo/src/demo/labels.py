"""Column labels."""


def check_label(label):
    """Return the label in lower case, with spaces replaced."""
    return str(label).strip().lower().replace(" ", "_")
