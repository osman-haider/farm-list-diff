# farm-list-diff

I did not find a public tool that explains, in plain sentences, what changed between two versions of a farm list.

## Run
Python 3.10+, no packages.

```
python make_sample.py
python farmdiff.py sample/old.geojson sample/new.geojson
python -m unittest
```

## Limits
Area is a planar estimate. Farms are matched by the `id` property. Holes and multipolygons are not handled. Made-up data only.

Not affiliated with Enveritas.
