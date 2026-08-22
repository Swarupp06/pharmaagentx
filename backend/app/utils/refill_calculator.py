"""Refill calculator utility – helper functions for refill date estimation."""
from datetime import datetime, timedelta
from typing import List


def calculate_days_remaining(last_order_date: datetime, quantity: int, daily_dose: float = 1.0) -> int:
    """
    Calculate days of supply remaining from the last order.

    Args:
        last_order_date: Date of last dispensing.
        quantity: Number of units dispensed.
        daily_dose: Average units consumed per day.

    Returns:
        Integer days remaining (min 0).
    """
    days_supply = quantity / daily_dose if daily_dose > 0 else quantity
    runout_date = last_order_date + timedelta(days=days_supply)
    remaining = (runout_date - datetime.utcnow()).days
    return max(0, remaining)


def predict_runout_date(last_order_date: datetime, quantity: int, daily_dose: float = 1.0) -> datetime:
    """Compute the expected runout datetime."""
    days_supply = quantity / daily_dose if daily_dose > 0 else quantity
    return last_order_date + timedelta(days=days_supply)


def compute_average_interval(order_dates: List[datetime]) -> float:
    """
    Compute the average interval (in days) between chronologically sorted order dates.

    Returns:
        Average days between orders, or 30.0 if insufficient data.
    """
    if len(order_dates) < 2:
        return 30.0

    intervals = [
        (order_dates[i + 1] - order_dates[i]).days
        for i in range(len(order_dates) - 1)
        if (order_dates[i + 1] - order_dates[i]).days > 0
    ]
    if not intervals:
        return 30.0

    return sum(intervals) / len(intervals)


def compute_adherence_score(expected_orders: int, actual_orders: int) -> float:
    """
    Compute medication adherence as a percentage.

    Args:
        expected_orders: Number of refills expected in the period.
        actual_orders: Number of refills actually placed.

    Returns:
        Score from 0.0 to 100.0.
    """
    if expected_orders <= 0:
        return 100.0
    return min(100.0, (actual_orders / expected_orders) * 100.0)
