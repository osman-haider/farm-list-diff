import unittest

from farmdiff import compare, hectares


def square(lon, lat, size=0.001):
    return {"type": "Polygon", "coordinates": [[[lon, lat], [lon + size, lat],
            [lon + size, lat + size], [lon, lat + size], [lon, lat]]]}


def point(lon, lat):
    return {"type": "Point", "coordinates": [lon, lat]}


def farms(*items):
    return {"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {"id": i, **extra}, "geometry": g}
        for i, g, extra in items]}


class CompareTest(unittest.TestCase):
    def test_same_list_is_quiet(self):
        a = farms(("A", square(-75.6, 4.5), {}))
        self.assertEqual(compare(a, a), [])

    def test_area_of_square_near_equator(self):
        self.assertAlmostEqual(hectares(square(0, 0)), 1.236, places=2)

    def test_swapped_coordinates(self):
        out = compare(farms(("A", point(-75.6, 4.5), {})), farms(("A", point(4.5, -75.6), {})))
        self.assertIn("swapped", out[0])

    def test_rename_is_not_remove_and_add(self):
        out = compare(farms(("A", point(1, 2), {})), farms(("B", point(1, 2), {})))
        self.assertEqual(out, ["A is now called B. The location did not change."])

    def test_large_point_needs_polygon(self):
        new = farms(("A", point(1, 2), {"area_ha": 6}))
        self.assertIn("needs a polygon", compare(new, new)[0])

    def test_small_gps_noise_ignored(self):
        self.assertEqual(compare(farms(("A", point(1, 2), {})), farms(("A", point(1.0001, 2), {}))), [])


if __name__ == "__main__":
    unittest.main()
