"""Sandbox module for DriverX runner pilot verification (issue #52)."""


def add(a: int, b: int) -> int:
    return a + b


def is_even(n: int) -> bool:
    return n % 2 == 0


def clamp(value: int, low: int, high: int) -> int:
    if low > high:
        return low
    if value < low:
        return low
    if value > high:
        return high
    return value
