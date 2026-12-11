"""Controls for full-width USB reference measurement on drilled copper."""
import unittest
from shapely.geometry import Point, box
from usb_plot_reference import measure_usb_reference


def trace(layer):
    return {"pcb_trace_id": "data", "subcircuit_connectivity_map_key": "usb",
            "route": [{"route_type": "wire", "layer": layer, "width": .16, "x": x, "y": 0}
                      for x in (0, 1)]}


def result(layer, copper):
    return measure_usb_reference([trace(layer)], {"usb": "USB_DP"}, copper)


class ReferenceProjection(unittest.TestCase):
    def test_matching_adjacent_ground(self):
        ground = box(-.1, -.1, 1.1, .1)
        self.assertTrue(result("top", {"inner1": [ground]})["full_width_coverage_pass"])
        self.assertTrue(result("bottom", {"inner2": [ground]})["full_width_coverage_pass"])
        self.assertFalse(result("inner2", {"inner1": [ground]})["full_width_coverage_pass"])

    def test_drilled_gap_and_narrow_reference(self):
        gap = box(-.1, -.1, 1.1, .1).difference(Point(.5, 0).buffer(.15))
        measured = result("top", {"inner1": [gap]})
        self.assertAlmostEqual(measured["unsupported_centerline_mm"], .3)
        self.assertFalse(measured["full_width_coverage_pass"])
        narrow = result("top", {"inner1": [box(-.1, -.04, 1.1, .04)]})
        self.assertEqual(narrow["unsupported_centerline_mm"], 0)
        self.assertFalse(narrow["full_width_coverage_pass"])

    def test_no_signal_does_not_pass(self):
        self.assertFalse(measure_usb_reference([], {}, {})["full_width_coverage_pass"])


if __name__ == "__main__":
    unittest.main()
