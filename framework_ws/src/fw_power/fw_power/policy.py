"""One-sample ceiling for the station adapter exercise. No device I/O."""

from math import isfinite

from fw_interfaces.msg import Budget


def ceiling(sample, now_ms, *, capacity_wh, reserve_wh, batch_wh, study_wh):
    limits = (capacity_wh, reserve_wh, batch_wh, study_wh)
    if not all(map(isfinite, limits)) or not (
        0 < reserve_wh < capacity_wh and 0 < batch_wh < study_wh <= capacity_wh - reserve_wh
    ):
        raise ValueError("Invalid operator limits")
    readings = (sample.remaining_wh, sample.load_w, sample.solar_w, sample.wind_w)
    if (not sample.valid or not 0 <= now_ms - sample.boot_ms <= 6000
            or not all(isfinite(x) and x >= 0 for x in readings)
            or sample.remaining_wh > capacity_wh):
        return Budget(boot_ms=now_ms, level=Budget.STOP, reason="invalid or stale")
    free = max(0.0, sample.remaining_wh - reserve_wh)
    if free == 0:
        level = Budget.STOP
    elif free < batch_wh:
        level = Budget.LIGHT
    elif free < study_wh:
        level = Budget.NORMAL
    else:
        level = Budget.SURPLUS
    return Budget(boot_ms=now_ms, level=level, headroom_wh=free, reason="measured balance")
