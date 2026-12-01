"""Unit tests for custom 2D raster graphics primitives."""

import math
import unittest

import pygame

import config
from core.game import Game
from graphics_lab.curves import cubic_bezier, quadratic_bezier
from graphics_lab.primitives import (
    bresenham_line,
    midpoint_circle,
    midpoint_ellipse,
)
from graphics_lab.transformations import (
    multiply_matrices,
    reflect_point,
    reflection_matrix,
    rotate_point,
    rotation_matrix,
    scale_point,
    scaling_matrix,
    transform_points,
    translate_point,
    translation_matrix,
)


class TestBresenhamLine(unittest.TestCase):
    """Verify Bresenham line rasterization across all octants and edge cases."""

    def _assert_valid_integer_unique(self, points):
        self.assertGreater(len(points), 0)
        for x, y in points:
            self.assertIsInstance(x, int)
            self.assertIsInstance(y, int)
        self.assertEqual(len(points), len(set(points)))

    def test_single_point_line(self):
        pts = bresenham_line(5, -3, 5, -3)
        self.assertEqual(pts, [(5, -3)])

    def test_horizontal_and_vertical_lines(self):
        horiz = bresenham_line(2, 4, 8, 4)
        self._assert_valid_integer_unique(horiz)
        self.assertEqual(set(horiz), {(x, 4) for x in range(2, 9)})

        vert = bresenham_line(-3, 1, -3, 7)
        self._assert_valid_integer_unique(vert)
        self.assertEqual(set(vert), {(-3, y) for y in range(1, 8)})

    def test_all_eight_octants_and_reversed_endpoints(self):
        # Eight octant vectors from origin (shallow & steep in all 4 quadrants)
        targets = [
            (10, 3),    # Octant 1: dx > dy > 0
            (3, 10),    # Octant 2: dy > dx > 0
            (-3, 10),   # Octant 3: dy > |dx|, dx < 0
            (-10, 3),   # Octant 4: |dx| > dy, dx < 0
            (-10, -3),  # Octant 5: |dx| > |dy|, dx < 0, dy < 0
            (-3, -10),  # Octant 6: |dy| > |dx|, dx < 0, dy < 0
            (3, -10),   # Octant 7: |dy| > dx, dy < 0
            (10, -3),   # Octant 8: dx > |dy|, dy < 0
            (6, 6),     # Exact 45-degree diagonal
        ]
        for x1, y1 in targets:
            forward = bresenham_line(0, 0, x1, y1)
            reverse = bresenham_line(x1, y1, 0, 0)

            self._assert_valid_integer_unique(forward)
            self._assert_valid_integer_unique(reverse)

            # Both endpoints included and reversed endpoints yield identical pixel set
            self.assertIn((0, 0), forward)
            self.assertIn((x1, y1), forward)
            self.assertEqual(set(forward), set(reverse))

            # Every consecutive step is 8-connected
            for (ax, ay), (bx, by) in zip(forward, forward[1:]):
                self.assertEqual(max(abs(bx - ax), abs(by - ay)), 1)


class TestMidpointCircle(unittest.TestCase):
    """Verify Midpoint Circle rasterization, symmetry, and edge cases."""

    def test_radius_zero_and_negative(self):
        self.assertEqual(midpoint_circle(10, -5, 0), [(10, -5)])
        with self.assertRaises(ValueError):
            midpoint_circle(0, 0, -1)

    def test_eight_way_symmetry_and_geometry(self):
        cx, cy = 12, -8
        for radius in (1, 5, 16, 35):
            pts = midpoint_circle(cx, cy, radius)
            pt_set = set(pts)

            # Integer, non-empty, duplicate-free
            self.assertEqual(len(pts), len(pt_set))
            for x, y in pts:
                self.assertIsInstance(x, int)
                self.assertIsInstance(y, int)

            # Cardinal points present
            for cardinal in (
                (cx + radius, cy),
                (cx - radius, cy),
                (cx, cy + radius),
                (cx, cy - radius),
            ):
                self.assertIn(cardinal, pt_set)

            # 8-way symmetry and radial accuracy
            for x, y in pts:
                dx = x - cx
                dy = y - cy
                for rx, ry in (
                    (dx, dy), (-dx, dy), (dx, -dy), (-dx, -dy),
                    (dy, dx), (-dy, dx), (dy, -dx), (-dy, -dx),
                ):
                    self.assertIn((cx + rx, cy + ry), pt_set)

                dist_err = abs((dx * dx + dy * dy) - radius * radius)
                self.assertLessEqual(dist_err, radius + 1)


class TestMidpointEllipse(unittest.TestCase):
    """Verify Midpoint Ellipse rasterization, symmetry, and zero-radius cases."""

    def test_zero_and_negative_radii(self):
        self.assertEqual(midpoint_ellipse(4, 7, 0, 0), [(4, 7)])

        vert = midpoint_ellipse(4, 7, 0, 5)
        self.assertEqual(len(vert), len(set(vert)))
        self.assertEqual(set(vert), {(4, y) for y in range(2, 13)})

        horiz = midpoint_ellipse(4, 7, 6, 0)
        self.assertEqual(len(horiz), len(set(horiz)))
        self.assertEqual(set(horiz), {(x, 7) for x in range(-2, 11)})

        with self.assertRaises(ValueError):
            midpoint_ellipse(0, 0, -1, 5)
        with self.assertRaises(ValueError):
            midpoint_ellipse(0, 0, 5, -1)

    def test_four_way_symmetry_and_geometry(self):
        cx, cy = -10, 15
        for rx, ry in ((12, 6), (8, 18), (25, 14), (10, 10)):
            pts = midpoint_ellipse(cx, cy, rx, ry)
            pt_set = set(pts)

            # Integer, non-empty, duplicate-free
            self.assertGreater(len(pts), 0)
            self.assertEqual(len(pts), len(pt_set))
            for x, y in pts:
                self.assertIsInstance(x, int)
                self.assertIsInstance(y, int)

            # Cardinal extrema present
            for cardinal in (
                (cx + rx, cy),
                (cx - rx, cy),
                (cx, cy + ry),
                (cx, cy - ry),
            ):
                self.assertIn(cardinal, pt_set)

            # 4-way symmetry and normalized ellipse equation accuracy
            for x, y in pts:
                dx = x - cx
                dy = y - cy
                for sx, sy in ((dx, dy), (-dx, dy), (dx, -dy), (-dx, -dy)):
                    self.assertIn((cx + sx, cy + sy), pt_set)

                norm_val = (dx / rx) ** 2 + (dy / ry) ** 2
                self.assertGreater(norm_val, 0.7)
                self.assertLess(norm_val, 1.35)


class TestBezierCurves(unittest.TestCase):
    """Verify Quadratic and Cubic Bezier curve sampling and edge cases."""

    def test_invalid_steps_raises_value_error(self):
        for bad_steps in (0, -1, -50, 2.5, "10", True, False, None):
            with self.assertRaises(ValueError):
                quadratic_bezier((0, 0), (5, 10), (10, 0), steps=bad_steps)
            with self.assertRaises(ValueError):
                cubic_bezier((0, 0), (3, 10), (7, 10), (10, 0), steps=bad_steps)

    def test_quadratic_endpoints_count_and_midpoint(self):
        p0, p1, p2 = (0, 0), (50, 100), (100, 0)
        pts = quadratic_bezier(p0, p1, p2, steps=20)

        self.assertEqual(len(pts), 21)
        self.assertEqual(pts[0], (0.0, 0.0))
        self.assertEqual(pts[-1], (100.0, 0.0))
        for x, y in pts:
            self.assertIsInstance(x, float)
            self.assertIsInstance(y, float)

        # At t = 0.5 (index 10): 0.25*P0 + 0.5*P1 + 0.25*P2 = (50.0, 50.0)
        self.assertAlmostEqual(pts[10][0], 50.0)
        self.assertAlmostEqual(pts[10][1], 50.0)

        # Default steps=100 -> 101 points
        self.assertEqual(len(quadratic_bezier(p0, p1, p2)), 101)

    def test_cubic_endpoints_count_and_midpoint(self):
        p0, p1, p2, p3 = (0, 0), (20, 80), (80, -80), (100, 0)
        pts = cubic_bezier(p0, p1, p2, p3, steps=20)

        self.assertEqual(len(pts), 21)
        self.assertEqual(pts[0], (0.0, 0.0))
        self.assertEqual(pts[-1], (100.0, 0.0))
        for x, y in pts:
            self.assertIsInstance(x, float)
            self.assertIsInstance(y, float)

        # At t = 0.5 (index 10): 0.125*P0 + 0.375*P1 + 0.375*P2 + 0.125*P3
        self.assertAlmostEqual(pts[10][0], 50.0)
        self.assertAlmostEqual(pts[10][1], 0.0)

        # Default steps=100 -> 101 points
        self.assertEqual(len(cubic_bezier(p0, p1, p2, p3)), 101)

    def test_smooth_progression_and_orientations(self):
        # Horizontal, vertical, and diagonal control-point arrangements
        configs = [
            ((0, 10), (40, 10), (80, 10)),          # Horizontal
            ((15, 0), (15, 50), (15, 100)),         # Vertical
            ((0, 0), (40, 60), (100, 100)),         # Diagonal
        ]
        for p0, p1, p2 in configs:
            pts = quadratic_bezier(p0, p1, p2, steps=40)
            dists = [
                math.hypot(bx - ax, by - ay)
                for (ax, ay), (bx, by) in zip(pts, pts[1:])
            ]
            # Every step is small and smooth (no sudden jumps)
            self.assertLess(max(dists), 5.0)
            self.assertGreater(min(dists), 0.0)

        # Horizontal line stays on y == 10, vertical stays on x == 15
        horiz = quadratic_bezier((0, 10), (40, 10), (80, 10), steps=10)
        for _, y in horiz:
            self.assertAlmostEqual(y, 10.0)

        vert = cubic_bezier((15, 0), (15, 30), (15, 70), (15, 100), steps=10)
        for x, _ in vert:
            self.assertAlmostEqual(x, 15.0)


class TestTransformations(unittest.TestCase):
    """Verify 2D transformations, matrices, pivots, composition, and validation."""

    def _assert_point_almost_equal(self, actual, expected):
        self.assertAlmostEqual(actual[0], expected[0], places=6)
        self.assertAlmostEqual(actual[1], expected[1], places=6)

    def test_translation_positive_and_negative(self):
        self._assert_point_almost_equal(translate_point((3, 4), 5, -2), (8.0, 2.0))
        self._assert_point_almost_equal(translate_point((-3, 7), -4, -9), (-7.0, -2.0))

    def test_scaling_uniform_non_uniform_and_pivot(self):
        # Uniform and non-uniform around origin
        self._assert_point_almost_equal(scale_point((3, -4), 2, 2), (6.0, -8.0))
        self._assert_point_almost_equal(scale_point((3, 4), 2, 0.5), (6.0, 2.0))

        # Scaling around non-origin pivot (10, 10)
        self._assert_point_almost_equal(
            scale_point((12, 15), 2, 3, origin=(10, 10)), (14.0, 25.0)
        )
        # Pivot point itself remains unchanged
        self._assert_point_almost_equal(
            scale_point((10, 10), 4, 5, origin=(10, 10)), (10.0, 10.0)
        )

    def test_rotation_angles_and_pivot(self):
        pt = (1, 0)
        self._assert_point_almost_equal(rotate_point(pt, 0), (1.0, 0.0))
        self._assert_point_almost_equal(rotate_point(pt, 90), (0.0, 1.0))
        self._assert_point_almost_equal(rotate_point(pt, 180), (-1.0, 0.0))
        self._assert_point_almost_equal(rotate_point(pt, 270), (0.0, -1.0))

        # Rotation around non-origin pivot (2, 3) by 90 degrees
        self._assert_point_almost_equal(
            rotate_point((5, 3), 90, origin=(2, 3)), (2.0, 6.0)
        )

    def test_reflection_axes(self):
        pt = (4, -7)
        self._assert_point_almost_equal(reflect_point(pt, axis="x"), (4.0, 7.0))
        self._assert_point_almost_equal(reflect_point(pt, axis="y"), (-4.0, -7.0))
        self._assert_point_almost_equal(reflect_point(pt, axis="origin"), (-4.0, 7.0))
        self._assert_point_almost_equal(reflect_point(pt, axis="X"), (4.0, 7.0))

    def test_matrix_application_consistency_and_composition(self):
        pts = [(0, 0), (2, 0), (2, 1), (0, 1)]

        # Individual matrices match point-wise functions
        t_mat = translation_matrix(5, -3)
        for p, tp in zip(pts, transform_points(pts, t_mat)):
            self._assert_point_almost_equal(tp, translate_point(p, 5, -3))

        s_mat = scaling_matrix(2, 3, origin=(1, 1))
        for p, sp in zip(pts, transform_points(pts, s_mat)):
            self._assert_point_almost_equal(sp, scale_point(p, 2, 3, origin=(1, 1)))

        r_mat = rotation_matrix(90, origin=(1, 1))
        for p, rp in zip(pts, transform_points(pts, r_mat)):
            self._assert_point_almost_equal(rp, rotate_point(p, 90, origin=(1, 1)))

        ref_mat = reflection_matrix("y")
        for p, fp in zip(pts, transform_points(pts, ref_mat)):
            self._assert_point_almost_equal(fp, reflect_point(p, "y"))

        # Composition: translate -> scale -> rotate
        composed = multiply_matrices(r_mat, multiply_matrices(s_mat, t_mat))
        via_composed = transform_points(pts, composed)
        via_steps = [
            rotate_point(
                scale_point(translate_point(p, 5, -3), 2, 3, origin=(1, 1)),
                90,
                origin=(1, 1),
            )
            for p in pts
        ]
        for a, b in zip(via_composed, via_steps):
            self._assert_point_almost_equal(a, b)

    def test_invalid_inputs_raise_value_error(self):
        # Malformed points
        for bad_pt in ((1,), (1, 2, 3), "12", (True, 2), (1, float("nan")), None):
            with self.assertRaises(ValueError):
                translate_point(bad_pt, 1, 1)

        # Unsupported reflection axis
        for bad_axis in ("z", "diagonal", "", 123, None):
            with self.assertRaises(ValueError):
                reflect_point((1, 2), axis=bad_axis)

        # Invalid matrices
        for bad_mat in (
            [[1, 0], [0, 1]],
            [[1, 0, 0], [0, 1, 0]],
            [[1, 0, 0], [0, "a", 0], [0, 0, 1]],
            "not a matrix",
        ):
            with self.assertRaises(ValueError):
                transform_points([(0, 0)], bad_mat)


class TestGraphicsLabScreen(unittest.TestCase):
    """Integration tests for the interactive GraphicsLabScreen."""

    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def _click(self, app, pos):
        evt = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"pos": pos, "button": 1})
        app.state_manager.handle_event(evt)

    def test_initialization_and_mode_switching(self):
        app = Game()
        app.state_manager.change_state(config.STATE_GRAPHICS_LAB)
        lab = app.state_manager.current_screen

        self.assertEqual(lab.mode, lab.MODE_PRIMITIVES)
        self.assertEqual(lab.primitive_tool, lab.PRIMITIVE_LINE)
        lab.draw(app.screen)

        self._click(app, lab.mode_buttons[lab.MODE_CURVES].rect.center)
        self.assertEqual(lab.mode, lab.MODE_CURVES)
        lab.draw(app.screen)

        self._click(app, lab.mode_buttons[lab.MODE_TRANSFORMATIONS].rect.center)
        self.assertEqual(lab.mode, lab.MODE_TRANSFORMATIONS)
        lab.draw(app.screen)

        self._click(app, lab.mode_buttons[lab.MODE_PRIMITIVES].rect.center)
        self.assertEqual(lab.mode, lab.MODE_PRIMITIVES)

    def test_coordinate_conversion_and_canvas_boundary_clipping(self):
        app = Game()
        app.state_manager.change_state(config.STATE_GRAPHICS_LAB)
        lab = app.state_manager.current_screen

        ox, oy = lab.canvas_rect.center
        self.assertEqual(lab.screen_to_cartesian(ox, oy), (0, 0))
        self.assertEqual(lab.cartesian_to_screen(0, 0), (ox, oy))

        # Screen Y down -> Cartesian Y flips sign
        cx, cy = lab.screen_to_cartesian(ox + 40, oy - 30)
        self.assertEqual((cx, cy), (40, 30))
        self.assertEqual(lab.cartesian_to_screen(40, 30), (ox + 40, oy - 30))

        self.assertTrue(lab.is_inside_canvas(ox, oy))
        self.assertFalse(lab.is_inside_canvas(10, 10))

        # Oversized circle must clip cleanly without touching pixels outside canvas
        lab.set_primitive_tool(lab.PRIMITIVE_CIRCLE)
        lab.circle_center = (0, 0)
        lab.circle_radius = 900
        lab.draw(app.screen)
        outside_pixel = app.screen.get_at((10, 10))[:3]
        self.assertEqual(outside_pixel, config.BG_DARK)

    def test_primitives_interaction_and_clear(self):
        app = Game()
        app.state_manager.change_state(config.STATE_GRAPHICS_LAB)
        lab = app.state_manager.current_screen

        # Click two points for a horizontal line through origin
        p0_screen = lab.cartesian_to_screen(-50, 0)
        p1_screen = lab.cartesian_to_screen(50, 0)
        self._click(app, p0_screen)
        self._click(app, p1_screen)
        self.assertEqual(lab.line_points, [(-50, 0), (50, 0)])

        lab.draw(app.screen)
        origin_pixel = app.screen.get_at(lab.cartesian_to_screen(0, 0))[:3]
        self.assertEqual(origin_pixel, config.ACCENT_CYAN)

        # Circle + Ellipse rendering
        self._click(app, lab.primitive_tool_buttons[lab.PRIMITIVE_CIRCLE].rect.center)
        lab.circle_radius = 40
        lab.draw(app.screen)
        circle_top = app.screen.get_at(lab.cartesian_to_screen(0, 40))[:3]
        self.assertEqual(circle_top, config.ACCENT_CYAN)

        self._click(app, lab.primitive_tool_buttons[lab.PRIMITIVE_ELLIPSE].rect.center)
        lab.ellipse_rx = 80
        lab.ellipse_ry = 40
        lab.draw(app.screen)
        ellipse_right = app.screen.get_at(lab.cartesian_to_screen(80, 0))[:3]
        self.assertEqual(ellipse_right, config.ACCENT_CYAN)

        # Clear Canvas resets primitives
        self._click(app, lab.primitive_clear_btn.rect.center)
        self.assertEqual(lab.line_points, [])
        self.assertEqual(lab.circle_radius, 0)
        self.assertEqual(lab.ellipse_rx, 0)
        self.assertEqual(lab.ellipse_ry, 0)

    def test_bezier_curves_interaction_and_clear(self):
        app = Game()
        app.state_manager.change_state(config.STATE_GRAPHICS_LAB)
        lab = app.state_manager.current_screen

        self._click(app, lab.mode_buttons[lab.MODE_CURVES].rect.center)
        self._click(app, lab.curve_clear_btn.rect.center)
        self.assertEqual(lab.curve_control_points, [])

        # Place 3 points for Quadratic Bezier
        for pt in ((-60, 0), (0, 80), (60, 0)):
            self._click(app, lab.cartesian_to_screen(*pt))
        self.assertEqual(len(lab.curve_control_points), 3)
        lab.draw(app.screen)

        # Switch to Cubic preset (4 points)
        self._click(app, lab.curve_type_buttons[lab.CURVE_CUBIC].rect.center)
        self.assertEqual(len(lab.curve_control_points), 4)
        lab.draw(app.screen)

    def test_transformations_and_reset_and_navigation(self):
        app = Game()
        app.state_manager.change_state(config.STATE_GRAPHICS_LAB)
        lab = app.state_manager.current_screen

        self._click(app, lab.mode_buttons[lab.MODE_TRANSFORMATIONS].rect.center)
        lab.apply_translation()
        lab.apply_scaling()
        lab.apply_rotation()
        lab.apply_reflection("x")
        self.assertEqual(lab.applied_count, 4)
        lab.draw(app.screen)

        # Reset restores identity matrix and zero count
        self._click(app, lab.transform_reset_btn.rect.center)
        self.assertEqual(lab.applied_count, 0)
        self.assertEqual(lab.current_matrix, lab._identity_matrix())

        # Navigation: Start Racing -> ESC -> Graphics Lab -> Back to Main Menu
        self._click(app, lab.nav_buttons[1].rect.center)
        self.assertEqual(app.state_manager.current_state_name, config.STATE_RACING)

        app.state_manager.change_state(config.STATE_GRAPHICS_LAB)
        self._click(app, lab.nav_buttons[0].rect.center)
        self.assertEqual(app.state_manager.current_state_name, config.STATE_MAIN_MENU)

        app.state_manager.change_state(config.STATE_GRAPHICS_LAB)
        esc_evt = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_ESCAPE})
        app.state_manager.handle_event(esc_evt)
        self.assertEqual(app.state_manager.current_state_name, config.STATE_MAIN_MENU)


if __name__ == "__main__":
    unittest.main()
