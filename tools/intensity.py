"""Emissions intensity per revenue unit calculator."""

def intensity_kg_per_1k_revenue(emissions_kg, revenue_usd):
    if revenue_usd <= 0:
        raise ValueError("revenue must be positive")
    if emissions_kg < 0:
        raise ValueError("emissions cannot be negative")
    return round(emissions_kg / (revenue_usd / 1000.0), 3)

def intensity_by_period(periods):
    """periods: list of (label, emissions_kg, revenue_usd)."""
    return {label: intensity_kg_per_1k_revenue(e, r) for label, e, r in periods}

def intensity_change(periods):
    """Percent change from first to last period; needs 2+ periods."""
    values = intensity_by_period(periods)
    labels = [p[0] for p in periods]
    if len(labels) < 2:
        raise ValueError("need at least two periods")
    first, last = values[labels[0]], values[labels[-1]]
    if first == 0:
        return 0.0
    return round(100.0 * (last - first) / first, 1)

def meets_target(periods, target):
    values = intensity_by_period(periods)
    return values[periods[-1][0]] <= target
