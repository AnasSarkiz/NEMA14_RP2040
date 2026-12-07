"""Read the nominal copper ring around a matched plated drill, in millimetres."""
import math

from shapely.geometry import Point


# Excellon positions are rounded to 0.0001 mm. These allowances cover export
# quantization and polygon approximation only, never fabrication tolerances.
POSITION_TOLERANCE = 0.0001
DIAMETER_TOLERANCE = 0.00001
COPPER_TOLERANCE = 0.0001


def required_copper(via, plated_drill):
    """Return the continuous annulus required on each layer for this via."""
    pad = via["outer_diameter"]
    if not math.isfinite(pad) or pad < 0.45 or via["hole_diameter"] != 0.30:
        raise ValueError("Expected at least a 0.45 mm pad and a 0.30 mm design drill")
    if plated_drill is None:
        raise ValueError("No matching plated hole")
    center = Point(via["x"], via["y"])
    if plated_drill.centroid.distance(center) > POSITION_TOLERANCE:
        raise ValueError("Plated drill center differs from via center")
    # Check the full boundary; a short slot can have the correct minor diameter.
    nominal_drill = plated_drill.centroid.buffer(0.30 / 2, quad_segs=128)
    if nominal_drill.hausdorff_distance(plated_drill) > DIAMETER_TOLERANCE / 2:
        raise ValueError("Plated opening differs from the 0.30 mm circular drill")
    outside = center.buffer(pad / 2 - COPPER_TOLERANCE, quad_segs=128)
    return outside.difference(plated_drill.buffer(COPPER_TOLERANCE))
