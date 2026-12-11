"""Screen solder-mask webs and stencil paste release on the plotted compact board."""
from collections import Counter

from shapely import get_parts
from shapely.strtree import STRtree


def mask_and_stencil(mask, paste, named_lands, *, bare_side=False):
    """All distances use mm. Foil examples screen geometry, independently of process approval."""
    names = [name for name, _ in named_lands]
    lands = STRtree([shape for _, shape in named_lands])

    def owners(opening):
        indices = lands.query(opening, predicate="intersects")
        return sorted(names[i] for i in indices if opening.intersection(lands.geometries[i]).area > 1e-5)

    openings = list(get_parts(mask))
    mask_tree = STRtree(openings)
    web_records = []
    for i, opening in enumerate(openings):
        # Only pairs nearer than the widest comparison threshold affect the screen.
        for j in mask_tree.query(opening, predicate="dwithin", distance=0.20001):
            if j > i:
                web_records.append((opening.distance(openings[j]), i, int(j)))
    threshold_counts = {f"{mm:.2f}": sum(gap < mm - 1e-5 for gap, _, _ in web_records)
                        for mm in (0.10, 0.13, 0.20)}
    nearest = None
    if web_records:
        gap, i, j = min(web_records)
        nearest = {"gap_mm": round(gap, 6), "lands": [owners(openings[i]), owners(openings[j])]}
    grouped = [pins for opening in openings if len(pins := owners(opening)) > 1]

    areas = []
    for opening in get_parts(paste):
        if opening.area <= 0 or opening.length <= 0:
            raise ValueError("Nonpositive plotted paste aperture")
        areas.append((opening.area / opening.length, owners(opening)))
    if bare_side and areas:
        raise ValueError("Plotted paste on an unpopulated face with no declared stencil")
    if not areas and not bare_side:
        raise ValueError("No plotted paste apertures")
    minimum, limiting = min(areas) if areas else (None, [])
    foils = {}
    for thickness in (() if bare_side else (0.08, 0.10, 0.12)):
        failing = [pins for area_per_perimeter, pins in areas if area_per_perimeter / thickness < .66 - 1e-6]
        parts = Counter(name for pins in failing for name in {p.split(".", 1)[0] for p in pins})
        foils[f"{thickness:.2f}"] = {"minimum_area_ratio": round(minimum / thickness, 6),
                                    "below_0_66": len(failing), "by_component": dict(sorted(parts.items()))}
    return {
        "mask_openings": len(openings), "multi_land_mask_openings": grouped,
        "closest_mask_web_within_0_20_mm": nearest, "web_pairs_below_mm": threshold_counts,
        "paste_openings": len(areas), "limiting_paste_lands": limiting,
        "maximum_nominal_foil_mm_at_0_66": round(minimum / .66, 6) if minimum is not None else None, "foil_thickness_mm": foils,
    }
