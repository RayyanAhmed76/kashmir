"""Map stored `type` values on users/scans to dashboard category keys."""

import re

# Keys returned by the dashboard API (stable for the frontend).
TYPE_DISTRIBUTOR = 'distributor'
TYPE_SALES_TEAM = 'sales_team'
TYPE_CROSS_FUNCTION = 'cross_function'
TYPE_TEST = 'test'

DASHBOARD_TYPE_ORDER = (
    TYPE_DISTRIBUTOR,
    TYPE_SALES_TEAM,
    TYPE_CROSS_FUNCTION,
    TYPE_TEST,
)

DASHBOARD_LABELS = {
    TYPE_DISTRIBUTOR: 'Distributor',
    TYPE_SALES_TEAM: 'Sales team',
    TYPE_CROSS_FUNCTION: 'Cross function',
    TYPE_TEST: 'Test',
}


def _norm_key(raw: str) -> str:
    s = raw.strip().lower()
    s = s.replace('_', ' ').replace('-', ' ')
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def bucket_for_scan_type(raw: str | None) -> str:
    """
    Map a stored scan/user `type` string to exactly one of the four dashboard keys.
    Legacy values (guest, vip, staff) are folded in so every scan counts in a tile.
    Anything else still unknown maps to `test` so the dashboard only ever shows four buckets.
    """
    if raw is None or not str(raw).strip():
        return TYPE_TEST
    key = _norm_key(raw)
    if key == 'distributor':
        return TYPE_DISTRIBUTOR
    if key in ('sales team', 'salesteam'):
        return TYPE_SALES_TEAM
    if key in ('cross function', 'crossfunction'):
        return TYPE_CROSS_FUNCTION
    if key == 'test':
        return TYPE_TEST
    # Common legacy labels from earlier seeds / admin
    if key == 'guest':
        return TYPE_DISTRIBUTOR
    if key == 'vip':
        return TYPE_SALES_TEAM
    if key == 'staff':
        return TYPE_CROSS_FUNCTION
    return TYPE_TEST
