"""Readback controls for a genuinely bare side and a missing stencil layer."""
from shapely.geometry import GeometryCollection, Point
from stencil_geometry import mask_and_stencil

land = Point(0, 0).buffer(0.5)
blank = GeometryCollection()
lands = [("U1.1", land)]
bare = mask_and_stencil(land, blank, lands, bare_side=True)
assert bare["paste_openings"] == 0 and bare["maximum_nominal_foil_mm_at_0_66"] is None
assert mask_and_stencil(land, land, lands)["paste_openings"] == 1
for paste, bare_side in [(blank, False), (land, True)]:
    try:
        mask_and_stencil(land, paste, lands, bare_side=bare_side)
    except ValueError:
        continue
    raise AssertionError("Unexpected success with an incorrect stencil")
print("Bare, missing, unexpected and populated stencil readbacks passed.")
