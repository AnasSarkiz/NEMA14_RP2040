import unittest

from shapely.geometry import LineString, Point, box

from via_plot_geometry import required_copper


class ViaPlotTests(unittest.TestCase):
    def via(self, diameter):
        return {"x": 2.0, "y": -1.0, "outer_diameter": diameter, "hole_diameter": 0.30}

    def test_aligned_and_quantized_legal_vias(self):
        center = Point(2, -1)
        drill = Point(2.00004, -1.00004).buffer(0.15, quad_segs=128)
        for pad in (0.45, 0.50, 0.60):
            with self.subTest(pad=pad):
                plotted = center.buffer(pad / 2, quad_segs=128).difference(drill)
                self.assertTrue(plotted.covers(required_copper(self.via(pad), drill)))

    def test_cut_or_undersized_land(self):
        center = Point(2, -1)
        drill = center.buffer(0.15, quad_segs=128)
        ring = required_copper(self.via(0.45), drill)
        plotted = center.buffer(0.225, quad_segs=128).difference(drill)
        self.assertFalse(plotted.difference(box(2.18, -1.01, 2.24, -0.99)).covers(ring))
        self.assertFalse(center.buffer(0.449 / 2, quad_segs=128).difference(drill).covers(ring))

    def test_drill_shape_size_position_and_board_rule(self):
        center = Point(2, -1)
        bad_drills = [None, center.buffer(0.145, quad_segs=128),
                      center.buffer(0.155, quad_segs=128),
                      Point(2.001, -1).buffer(0.15, quad_segs=128),
                      LineString([(1.99, -1), (2.01, -1)]).buffer(0.15, quad_segs=128)]
        for drill in bad_drills:
            with self.assertRaises(ValueError):
                required_copper(self.via(0.45), drill)
        with self.assertRaises(ValueError):
            required_copper(self.via(0.449), center.buffer(0.15, quad_segs=128))


if __name__ == "__main__":
    unittest.main()
