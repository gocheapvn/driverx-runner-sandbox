"""Sandbox module for DriverX runner pilot verification (issue #52)."""


def add(a: int, b: int) -> int:
    return a + b


def is_even(n: int) -> bool:
    return n % 2 == 0


def to_percent(part: int, total: int) -> int:
    if total == 0:
        return 0
    return round(part * 100 / total)
