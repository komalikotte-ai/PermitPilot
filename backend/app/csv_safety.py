"""Helpers for producing CSV files safe to open in spreadsheet applications."""


def spreadsheet_safe(value):
    """Neutralize values that spreadsheet software may interpret as formulas.

    Prefixing a leading apostrophe prevents formula evaluation in common
    spreadsheet applications while leaving ordinary text unchanged.
    """
    if not isinstance(value, str):
        return value

    if value.startswith(("\t", "\r", "\n")) or value.lstrip(" \t\r\n").startswith(
        ("=", "+", "-", "@")
    ):
        return "'" + value

    return value
