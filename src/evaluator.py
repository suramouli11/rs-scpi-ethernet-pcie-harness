from dataclasses import dataclass


@dataclass
class LimitResult:
    metric: str
    measured: float
    limit: float
    direction: str  # "max" | "min"
    status: str     # "PASS" | "MARGIN" | "FAIL"
    margin_pct: float


def evaluate_limit(metric: str, measured: float, limit: float, direction: str = "max", guard_band_pct: float = 10.0) -> LimitResult:
    if direction == "max":
        ok = measured <= limit
        margin_pct = ((limit - measured) / limit) * 100.0 if limit != 0 else 0.0
    else:
        ok = measured >= limit
        margin_pct = ((measured - limit) / limit) * 100.0 if limit != 0 else 0.0

    if not ok:
        status = "FAIL"
    elif margin_pct < guard_band_pct:
        status = "MARGIN"
    else:
        status = "PASS"

    return LimitResult(
        metric=metric,
        measured=measured,
        limit=limit,
        direction=direction,
        status=status,
        margin_pct=round(margin_pct, 2),
    )
