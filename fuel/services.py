from decimal import Decimal

from fuel.models import FuelReading


def get_readings(generator):
    return list(
        FuelReading.objects.filter(generator=generator).order_by("recorded_at")
    )


def calculate_consumption(readings):
    consumed = Decimal("0")
    refills = 0
    for prev, curr in zip(readings, readings[1:]):
        diff = prev.level_litres - curr.level_litres
        if diff > 0:
            consumed += diff
        elif diff < 0:
            refills += 1
    return consumed, refills


def is_low_fuel(level, tank_capacity, threshold_pct):
    percent = level / tank_capacity * 100
    return percent < threshold_pct, percent
