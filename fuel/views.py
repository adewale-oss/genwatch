from decimal import Decimal

from django.http import JsonResponse
from django.shortcuts import get_object_or_404

from equipment.models import Generator
from fuel import services


def generator_report(request, generator_id):
    generator = get_object_or_404(Generator, pk=generator_id)
    readings = services.get_readings(generator)

    if not readings:
        return JsonResponse({"generator": generator.name, "readings": 0})

    consumed, refills = services.calculate_consumption(readings)
    current = readings[-1].level_litres
    low_fuel, percent = services.is_low_fuel(
        current, generator.tank_capacity_litres, generator.low_fuel_threshold_pct
    )

    # TODO: move to services - flags more than 15% of the tank lost within an hour
    sudden_drops = []
    for prev, curr in zip(readings, readings[1:]):
        hours = (curr.recorded_at - prev.recorded_at).total_seconds() / 3600
        drop = prev.level_litres - curr.level_litres
        if hours <= 1 and drop > generator.tank_capacity_litres * Decimal("0.15"):
            sudden_drops.append(
                {"at": curr.recorded_at.isoformat(), "litres": str(drop)}
            )

    return JsonResponse(
        {
            "generator": generator.name,
            "site": generator.site.name,
            "readings": len(readings),
            "current_litres": str(current),
            "current_percent": round(float(percent), 1),
            "low_fuel": low_fuel,
            "consumed_litres": str(consumed),
            "refills": refills,
            "sudden_drops": sudden_drops,
        }
    )
