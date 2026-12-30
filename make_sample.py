"""Writes two made-up farm lists with a few realistic differences."""
import json

from test_farmdiff import farms, point, square

old = farms(("F-001", square(-75.700, 4.500), {}), ("F-002", square(-75.710, 4.510), {}),
            ("F-003", point(-75.720, 4.520), {}), ("F-004", square(-75.730, 4.530), {}),
            ("F-005", point(-75.740, 4.540), {}))
new = farms(("F-001", square(-75.700, 4.500), {}), ("F-002", square(-75.710, 4.510, 0.0016), {}),
            ("F-003", point(4.520, -75.720), {}), ("F-104", square(-75.730, 4.530), {}),
            ("F-006", point(-75.750, 4.550), {"area_ha": 7}))

for name, data in (("old", old), ("new", new)):
    with open(f"sample/{name}.geojson", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
