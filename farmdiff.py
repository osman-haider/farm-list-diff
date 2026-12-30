"""Explain what changed between two submissions of a farm list (GeoJSON).

Made for the support question "why is my result different from last time?"
Usage: python farmdiff.py old.geojson new.geojson
"""
import json
import math
import sys

MOVED_M = 30          # smaller shifts are treated as GPS noise
AREA_CHANGE = 0.10    # relative change in polygon area worth reporting
POINT_LIMIT_HA = 4    # EUDR: plots above this need a polygon


def ring(geometry):
    if geometry["type"] == "Point":
        return [geometry["coordinates"]]
    if geometry["type"] == "Polygon":
        return geometry["coordinates"][0]
    raise ValueError("unsupported geometry: " + geometry["type"])


def centre(geometry):
    points = ring(geometry)
    if len(points) > 1 and points[0] == points[-1]:
        points = points[:-1]
    return (sum(p[0] for p in points) / len(points),
            sum(p[1] for p in points) / len(points))


def metres(a, b):
    lon1, lat1, lon2, lat2 = map(math.radians, (*a, *b))
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6_371_000 * math.asin(math.sqrt(h))


def hectares(geometry):
    """Planar approximation, fine for farm sized plots."""
    if geometry["type"] != "Polygon":
        return None
    points = ring(geometry)
    lat0 = math.radians(sum(p[1] for p in points) / len(points))
    xy = [(math.radians(x) * 6_371_000 * math.cos(lat0), math.radians(y) * 6_371_000)
          for x, y in points]
    twice = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(xy, xy[1:] + xy[:1]))
    return abs(twice) / 2 / 10_000


def load(collection):
    farms, problems = {}, []
    for number, feature in enumerate(collection["features"], 1):
        farm_id = str(feature.get("properties", {}).get("id") or f"row {number}")
        if farm_id in farms:
            problems.append(f"{farm_id}: this ID appears more than once; only the last row was compared.")
        farms[farm_id] = feature
    return farms, problems


def compare(old, new):
    old_farms, _ = load(old)
    new_farms, messages = load(new)
    removed = [i for i in old_farms if i not in new_farms]
    added = [i for i in new_farms if i not in old_farms]

    # Same shape under a new ID is a rename, not a removal plus an addition.
    for gone in list(removed):
        for fresh in list(added):
            if old_farms[gone]["geometry"] == new_farms[fresh]["geometry"]:
                messages.append(f"{gone} is now called {fresh}. The location did not change.")
                removed.remove(gone)
                added.remove(fresh)
                break
    messages += [f"{i}: in the old list, missing from the new one." for i in removed]
    messages += [f"{i}: new farm, not in the old list." for i in added]

    for farm_id in old_farms.keys() & new_farms.keys():
        a, b = old_farms[farm_id]["geometry"], new_farms[farm_id]["geometry"]
        if a == b:
            continue
        before, after = centre(a), centre(b)
        shift = metres(before, after)
        if shift > 1000 and metres(before, (after[1], after[0])) < MOVED_M:
            messages.append(f"{farm_id}: latitude and longitude look swapped in the new list.")
            continue
        if a["type"] != b["type"]:
            messages.append(f"{farm_id}: changed from {a['type']} to {b['type']}.")
        if shift > MOVED_M:
            messages.append(f"{farm_id}: centre moved {shift:,.0f} m.")
        x, y = hectares(a), hectares(b)
        if x and y and abs(y - x) / x > AREA_CHANGE:
            messages.append(f"{farm_id}: area changed from {x:.2f} ha to {y:.2f} ha.")

    for farm_id, feature in new_farms.items():
        declared = feature.get("properties", {}).get("area_ha")
        if feature["geometry"]["type"] == "Point" and declared and float(declared) > POINT_LIMIT_HA:
            messages.append(f"{farm_id}: sent as a point but declared as {declared} ha; it needs a polygon.")

    seen = {}
    for farm_id, feature in new_farms.items():
        key = json.dumps(feature["geometry"], sort_keys=True)
        if key in seen:
            messages.append(f"{farm_id} and {seen[key]}: exactly the same location under two IDs.")
        seen[key] = farm_id
    return sorted(messages)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f, open(sys.argv[2], encoding="utf-8") as g:
        found = compare(json.load(f), json.load(g))
    print("\n".join(found) or "No differences that matter.")
