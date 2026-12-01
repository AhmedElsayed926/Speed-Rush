"""Interactive 2D Computer Graphics Lab screen for Speed Rush."""

import pygame

import config
from graphics_lab.curves import cubic_bezier, quadratic_bezier
from graphics_lab.primitives import (
    bresenham_line,
    midpoint_circle,
    midpoint_ellipse,
)
from graphics_lab.transformations import (
    multiply_matrices,
    reflection_matrix,
    rotation_matrix,
    scaling_matrix,
    transform_points,
    translation_matrix,
)
from ui.buttons import Button


class GraphicsLabScreen:
    """Interactive educational Graphics Lab for primitives, curves, and transforms."""

    MODE_PRIMITIVES = "primitives"
    MODE_CURVES = "curves"
    MODE_TRANSFORMATIONS = "transformations"

    PRIMITIVE_LINE = "line"
    PRIMITIVE_CIRCLE = "circle"
    PRIMITIVE_ELLIPSE = "ellipse"

    CURVE_QUADRATIC = "quadratic"
    CURVE_CUBIC = "cubic"

    SHAPE_TRIANGLE = "triangle"
    SHAPE_SQUARE = "square"
    SHAPE_ARROW = "arrow"

    GRID_STEP = 20

    def __init__(self, state_manager):
        self.state_manager = state_manager

        self.title_font = pygame.font.SysFont("arial", 28, bold=True)
        self.section_font = pygame.font.SysFont("arial", 16, bold=True)
        self.body_font = pygame.font.SysFont("arial", 15)
        self.small_font = pygame.font.SysFont("arial", 13, bold=True)
        self.nav_font = pygame.font.SysFont("arial", 16, bold=True)

        # Layout regions inside 960x640 window
        self.control_panel_rect = pygame.Rect(24, 72, 280, 496)
        self.canvas_rect = pygame.Rect(320, 72, 616, 496)
        self.status_rect = pygame.Rect(24, 580, 912, 44)

        self.nav_buttons = [
            Button(
                rect=(534, 16, 196, 40),
                text="Back to Main Menu",
                font=self.nav_font,
                action=lambda: self.state_manager.change_state(config.STATE_MAIN_MENU),
                accent_color=config.ACCENT_AMBER,
            ),
            Button(
                rect=(744, 16, 192, 40),
                text="Start Racing",
                font=self.nav_font,
                action=lambda: self.state_manager.change_state(config.STATE_RACING),
                accent_color=config.ACCENT_CYAN,
            ),
        ]

        self.mode_buttons = {
            self.MODE_PRIMITIVES: Button(
                rect=(32, 82, 86, 34),
                text="Primitives",
                font=self.small_font,
                action=lambda: self.set_mode(self.MODE_PRIMITIVES),
                accent_color=config.ACCENT_CYAN,
            ),
            self.MODE_CURVES: Button(
                rect=(122, 82, 84, 34),
                text="Curves",
                font=self.small_font,
                action=lambda: self.set_mode(self.MODE_CURVES),
                accent_color=config.ACCENT_AMBER,
            ),
            self.MODE_TRANSFORMATIONS: Button(
                rect=(210, 82, 86, 34),
                text="Transform",
                font=self.small_font,
                action=lambda: self.set_mode(self.MODE_TRANSFORMATIONS),
                accent_color=config.ACCENT_RED,
            ),
        }

        self._build_primitive_buttons()
        self._build_curve_buttons()
        self._build_transformation_buttons()

        self.mode = self.MODE_PRIMITIVES
        self.hover_cartesian = None
        self.status_message = ""
        self._init_lab_state()

    def _init_lab_state(self):
        """Initialize default parameters and sample shapes for all three modes."""
        # Primitives state
        self.primitive_tool = self.PRIMITIVE_LINE
        self.line_points = [(-140, -80), (160, 100)]
        self.line_pending_start = None
        self.circle_center = (0, 0)
        self.circle_radius = 90
        self.ellipse_center = (0, 0)
        self.ellipse_rx = 140
        self.ellipse_ry = 80

        # Curves state
        self.curve_type = self.CURVE_QUADRATIC
        self.curve_steps = 80
        self.curve_control_points = [(-180, -80), (0, 140), (180, -80)]

        # Transformations state
        self.shape_name = self.SHAPE_TRIANGLE
        self.tx = 40
        self.ty = 20
        self.sx = 1.25
        self.sy = 1.25
        self.angle_deg = 30
        self.applied_count = 0
        self.current_matrix = self._identity_matrix()

        self._update_status_message()

    def _identity_matrix(self):
        """Return a 3x3 identity transformation matrix."""
        return [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 1.0],
        ]

    def _build_primitive_buttons(self):
        """Create buttons for the Primitives tab."""
        self.primitive_tool_buttons = {
            self.PRIMITIVE_LINE: Button(
                rect=(32, 130, 84, 34),
                text="Line",
                font=self.small_font,
                action=lambda: self.set_primitive_tool(self.PRIMITIVE_LINE),
                accent_color=config.ACCENT_CYAN,
            ),
            self.PRIMITIVE_CIRCLE: Button(
                rect=(122, 130, 84, 34),
                text="Circle",
                font=self.small_font,
                action=lambda: self.set_primitive_tool(self.PRIMITIVE_CIRCLE),
                accent_color=config.ACCENT_CYAN,
            ),
            self.PRIMITIVE_ELLIPSE: Button(
                rect=(212, 130, 84, 34),
                text="Ellipse",
                font=self.small_font,
                action=lambda: self.set_primitive_tool(self.PRIMITIVE_ELLIPSE),
                accent_color=config.ACCENT_CYAN,
            ),
        }

        self.line_sample_btn = Button(
            rect=(32, 290, 264, 36),
            text="Load Sample Line",
            font=self.small_font,
            action=self._load_sample_primitive,
            accent_color=config.ACCENT_CYAN,
        )
        self.circle_adjust_buttons = [
            Button(
                rect=(32, 240, 56, 34),
                text="-10",
                font=self.small_font,
                action=lambda: self._adjust_circle_radius(-10),
                accent_color=config.ACCENT_CYAN,
            ),
            Button(
                rect=(96, 240, 56, 34),
                text="+10",
                font=self.small_font,
                action=lambda: self._adjust_circle_radius(10),
                accent_color=config.ACCENT_CYAN,
            ),
            Button(
                rect=(164, 240, 132, 34),
                text="Reset Center",
                font=self.small_font,
                action=self._load_sample_primitive,
                accent_color=config.ACCENT_CYAN,
            ),
        ]
        self.ellipse_adjust_buttons = [
            Button(
                rect=(32, 232, 56, 32),
                text="RX -",
                font=self.small_font,
                action=lambda: self._adjust_ellipse_radii(-10, 0),
                accent_color=config.ACCENT_CYAN,
            ),
            Button(
                rect=(96, 232, 56, 32),
                text="RX +",
                font=self.small_font,
                action=lambda: self._adjust_ellipse_radii(10, 0),
                accent_color=config.ACCENT_CYAN,
            ),
            Button(
                rect=(32, 296, 56, 32),
                text="RY -",
                font=self.small_font,
                action=lambda: self._adjust_ellipse_radii(0, -10),
                accent_color=config.ACCENT_CYAN,
            ),
            Button(
                rect=(96, 296, 56, 32),
                text="RY +",
                font=self.small_font,
                action=lambda: self._adjust_ellipse_radii(0, 10),
                accent_color=config.ACCENT_CYAN,
            ),
            Button(
                rect=(164, 296, 132, 32),
                text="Reset Center",
                font=self.small_font,
                action=self._load_sample_primitive,
                accent_color=config.ACCENT_CYAN,
            ),
        ]
        self.primitive_clear_btn = Button(
            rect=(32, 514, 264, 40),
            text="Clear Canvas",
            font=self.nav_font,
            action=self.clear_active_mode,
            accent_color=config.ACCENT_RED,
        )

    def _build_curve_buttons(self):
        """Create buttons for the Bezier Curves tab."""
        self.curve_type_buttons = {
            self.CURVE_QUADRATIC: Button(
                rect=(32, 130, 128, 34),
                text="Quadratic (3 pts)",
                font=self.small_font,
                action=lambda: self.set_curve_type(self.CURVE_QUADRATIC),
                accent_color=config.ACCENT_AMBER,
            ),
            self.CURVE_CUBIC: Button(
                rect=(168, 130, 128, 34),
                text="Cubic (4 pts)",
                font=self.small_font,
                action=lambda: self.set_curve_type(self.CURVE_CUBIC),
                accent_color=config.ACCENT_AMBER,
            ),
        }
        self.curve_param_buttons = [
            Button(
                rect=(32, 206, 56, 32),
                text="-20",
                font=self.small_font,
                action=lambda: self._adjust_curve_steps(-20),
                accent_color=config.ACCENT_AMBER,
            ),
            Button(
                rect=(96, 206, 56, 32),
                text="+20",
                font=self.small_font,
                action=lambda: self._adjust_curve_steps(20),
                accent_color=config.ACCENT_AMBER,
            ),
            Button(
                rect=(164, 206, 132, 32),
                text="Load Preset",
                font=self.small_font,
                action=self._load_curve_preset,
                accent_color=config.ACCENT_AMBER,
            ),
        ]
        self.curve_clear_btn = Button(
            rect=(32, 514, 264, 40),
            text="Clear Points",
            font=self.nav_font,
            action=self.clear_active_mode,
            accent_color=config.ACCENT_RED,
        )

    def _build_transformation_buttons(self):
        """Create buttons for the Transformations tab."""
        self.shape_buttons = {
            self.SHAPE_TRIANGLE: Button(
                rect=(32, 130, 84, 32),
                text="Triangle",
                font=self.small_font,
                action=lambda: self.set_shape(self.SHAPE_TRIANGLE),
                accent_color=config.ACCENT_CYAN,
            ),
            self.SHAPE_SQUARE: Button(
                rect=(122, 130, 84, 32),
                text="Square",
                font=self.small_font,
                action=lambda: self.set_shape(self.SHAPE_SQUARE),
                accent_color=config.ACCENT_CYAN,
            ),
            self.SHAPE_ARROW: Button(
                rect=(212, 130, 84, 32),
                text="Arrow",
                font=self.small_font,
                action=lambda: self.set_shape(self.SHAPE_ARROW),
                accent_color=config.ACCENT_CYAN,
            ),
        }

        self.transform_buttons = [
            # Translation TX, TY + Apply
            Button(
                rect=(32, 196, 36, 30),
                text="-X",
                font=self.small_font,
                action=lambda: self._adjust_translation(-20, 0),
                accent_color=config.ACCENT_CYAN,
            ),
            Button(
                rect=(72, 196, 36, 30),
                text="+X",
                font=self.small_font,
                action=lambda: self._adjust_translation(20, 0),
                accent_color=config.ACCENT_CYAN,
            ),
            Button(
                rect=(116, 196, 36, 30),
                text="-Y",
                font=self.small_font,
                action=lambda: self._adjust_translation(0, -20),
                accent_color=config.ACCENT_CYAN,
            ),
            Button(
                rect=(156, 196, 36, 30),
                text="+Y",
                font=self.small_font,
                action=lambda: self._adjust_translation(0, 20),
                accent_color=config.ACCENT_CYAN,
            ),
            Button(
                rect=(200, 196, 96, 30),
                text="Translate",
                font=self.small_font,
                action=self.apply_translation,
                accent_color=config.ACCENT_AMBER,
            ),
            # Scaling SX, SY + Apply
            Button(
                rect=(32, 260, 36, 30),
                text="-X",
                font=self.small_font,
                action=lambda: self._adjust_scale(-0.25, 0.0),
                accent_color=config.ACCENT_CYAN,
            ),
            Button(
                rect=(72, 260, 36, 30),
                text="+X",
                font=self.small_font,
                action=lambda: self._adjust_scale(0.25, 0.0),
                accent_color=config.ACCENT_CYAN,
            ),
            Button(
                rect=(116, 260, 36, 30),
                text="-Y",
                font=self.small_font,
                action=lambda: self._adjust_scale(0.0, -0.25),
                accent_color=config.ACCENT_CYAN,
            ),
            Button(
                rect=(156, 260, 36, 30),
                text="+Y",
                font=self.small_font,
                action=lambda: self._adjust_scale(0.0, 0.25),
                accent_color=config.ACCENT_CYAN,
            ),
            Button(
                rect=(200, 260, 96, 30),
                text="Scale",
                font=self.small_font,
                action=self.apply_scaling,
                accent_color=config.ACCENT_AMBER,
            ),
            # Rotation Angle + Apply
            Button(
                rect=(32, 324, 56, 30),
                text="-15",
                font=self.small_font,
                action=lambda: self._adjust_angle(-15),
                accent_color=config.ACCENT_CYAN,
            ),
            Button(
                rect=(96, 324, 56, 30),
                text="+15",
                font=self.small_font,
                action=lambda: self._adjust_angle(15),
                accent_color=config.ACCENT_CYAN,
            ),
            Button(
                rect=(164, 324, 132, 30),
                text="Rotate",
                font=self.small_font,
                action=self.apply_rotation,
                accent_color=config.ACCENT_AMBER,
            ),
            # Reflection buttons
            Button(
                rect=(32, 388, 84, 32),
                text="Reflect X",
                font=self.small_font,
                action=lambda: self.apply_reflection("x"),
                accent_color=config.ACCENT_RED,
            ),
            Button(
                rect=(122, 388, 84, 32),
                text="Reflect Y",
                font=self.small_font,
                action=lambda: self.apply_reflection("y"),
                accent_color=config.ACCENT_RED,
            ),
            Button(
                rect=(212, 388, 84, 32),
                text="Origin",
                font=self.small_font,
                action=lambda: self.apply_reflection("origin"),
                accent_color=config.ACCENT_RED,
            ),
        ]
        self.transform_reset_btn = Button(
            rect=(32, 514, 264, 40),
            text="Reset Transform",
            font=self.nav_font,
            action=self.clear_active_mode,
            accent_color=config.ACCENT_RED,
        )

    def on_enter(self):
        """Reset transient hover state when entering the Graphics Lab."""
        self.hover_cartesian = None
        self._update_status_message()

    def screen_to_cartesian(self, sx, sy):
        """Convert window pixel coordinates to centered Cartesian (x, y) coords."""
        return (int(sx - self.canvas_rect.centerx), int(self.canvas_rect.centery - sy))

    def cartesian_to_screen(self, cx, cy):
        """Convert centered Cartesian (x, y) coords to window pixel coordinates."""
        return (
            int(round(self.canvas_rect.centerx + cx)),
            int(round(self.canvas_rect.centery - cy)),
        )

    def is_inside_canvas(self, sx, sy):
        """Return True if window coordinate (sx, sy) lies inside the canvas."""
        return self.canvas_rect.collidepoint(sx, sy)

    def set_mode(self, mode):
        """Switch between Primitives, Curves, and Transformations tabs."""
        self.mode = mode
        self._update_status_message()

    def set_primitive_tool(self, tool):
        """Select Line, Circle, or Ellipse inside the Primitives tab."""
        self.primitive_tool = tool
        self.line_pending_start = None
        self._update_status_message()

    def set_curve_type(self, curve_type):
        """Switch between Quadratic and Cubic Bezier curves."""
        self.curve_type = curve_type
        self._load_curve_preset()

    def set_shape(self, shape_name):
        """Select the base geometric shape in the Transformations tab."""
        self.shape_name = shape_name
        self._update_status_message()

    def clear_active_mode(self):
        """Clear or reset the active tab's drawings or transformations."""
        if self.mode == self.MODE_PRIMITIVES:
            self.line_points = []
            self.line_pending_start = None
            self.circle_radius = 0
            self.ellipse_rx = 0
            self.ellipse_ry = 0
        elif self.mode == self.MODE_CURVES:
            self.curve_control_points = []
        elif self.mode == self.MODE_TRANSFORMATIONS:
            self.current_matrix = self._identity_matrix()
            self.applied_count = 0
            self.tx = 40
            self.ty = 20
            self.sx = 1.25
            self.sy = 1.25
            self.angle_deg = 30
        self._update_status_message()

    def _load_sample_primitive(self):
        """Restore default sample parameters for the active primitive tool."""
        if self.primitive_tool == self.PRIMITIVE_LINE:
            self.line_points = [(-140, -80), (160, 100)]
            self.line_pending_start = None
        elif self.primitive_tool == self.PRIMITIVE_CIRCLE:
            self.circle_center = (0, 0)
            self.circle_radius = 90
        elif self.primitive_tool == self.PRIMITIVE_ELLIPSE:
            self.ellipse_center = (0, 0)
            self.ellipse_rx = 140
            self.ellipse_ry = 80
        self._update_status_message()

    def _load_curve_preset(self):
        """Populate default control points for Quadratic or Cubic Bezier."""
        if self.curve_type == self.CURVE_QUADRATIC:
            self.curve_control_points = [(-180, -80), (0, 140), (180, -80)]
        else:
            self.curve_control_points = [
                (-200, -80),
                (-80, 160),
                (80, -160),
                (200, 80),
            ]
        self._update_status_message()

    def _adjust_circle_radius(self, delta):
        self.circle_radius = max(0, min(230, self.circle_radius + delta))
        self._update_status_message()

    def _adjust_ellipse_radii(self, drx, dry):
        self.ellipse_rx = max(0, min(280, self.ellipse_rx + drx))
        self.ellipse_ry = max(0, min(220, self.ellipse_ry + dry))
        self._update_status_message()

    def _adjust_curve_steps(self, delta):
        self.curve_steps = max(10, min(200, self.curve_steps + delta))
        self._update_status_message()

    def _adjust_translation(self, dtx, dty):
        self.tx = max(-200, min(200, self.tx + dtx))
        self.ty = max(-200, min(200, self.ty + dty))

    def _adjust_scale(self, dsx, dsy):
        self.sx = round(max(0.25, min(3.0, self.sx + dsx)), 2)
        self.sy = round(max(0.25, min(3.0, self.sy + dsy)), 2)

    def _adjust_angle(self, dangle):
        self.angle_deg = (self.angle_deg + dangle) % 360

    def apply_translation(self):
        """Compose a translation matrix onto the current transformation."""
        mat = translation_matrix(self.tx, self.ty)
        self.current_matrix = multiply_matrices(mat, self.current_matrix)
        self.applied_count += 1
        self._update_status_message()

    def apply_scaling(self):
        """Compose a scaling matrix onto the current transformation."""
        mat = scaling_matrix(self.sx, self.sy, origin=(0, 0))
        self.current_matrix = multiply_matrices(mat, self.current_matrix)
        self.applied_count += 1
        self._update_status_message()

    def apply_rotation(self):
        """Compose a rotation matrix onto the current transformation."""
        mat = rotation_matrix(self.angle_deg, origin=(0, 0))
        self.current_matrix = multiply_matrices(mat, self.current_matrix)
        self.applied_count += 1
        self._update_status_message()

    def apply_reflection(self, axis):
        """Compose a reflection matrix onto the current transformation."""
        mat = reflection_matrix(axis)
        self.current_matrix = multiply_matrices(mat, self.current_matrix)
        self.applied_count += 1
        self._update_status_message()

    def _get_base_shape_points(self):
        """Return Cartesian vertices for the selected transformation shape."""
        if self.shape_name == self.SHAPE_SQUARE:
            return [(-50, -50), (50, -50), (50, 50), (-50, 50)]
        if self.shape_name == self.SHAPE_ARROW:
            return [(0, 80), (55, 20), (22, 20), (22, -70), (-22, -70), (-22, 20), (-55, 20)]
        return [(-60, -45), (60, -45), (0, 75)]

    def _update_status_message(self):
        """Update the bottom instruction banner for the active tool."""
        if self.mode == self.MODE_PRIMITIVES:
            if self.primitive_tool == self.PRIMITIVE_LINE:
                if self.line_pending_start is not None:
                    self.status_message = (
                        f"Bresenham Line: start {self.line_pending_start} set — click end point on canvas."
                    )
                else:
                    self.status_message = (
                        "Bresenham Line: click two endpoints on the canvas to rasterize."
                    )
            elif self.primitive_tool == self.PRIMITIVE_CIRCLE:
                self.status_message = (
                    "Midpoint Circle: click canvas to set center, use -10/+10 to adjust radius."
                )
            else:
                self.status_message = (
                    "Midpoint Ellipse: click canvas to set center, use RX/RY buttons to adjust radii."
                )
        elif self.mode == self.MODE_CURVES:
            required = 3 if self.curve_type == self.CURVE_QUADRATIC else 4
            placed = len(self.curve_control_points)
            self.status_message = (
                f"Bezier Curve ({self.curve_type}): {placed}/{required} control points placed. "
                "Click canvas to place points or use Load Preset."
            )
        else:
            self.status_message = (
                f"2D Transformations ({self.shape_name}): adjust parameters and click Apply/Reflect. "
                f"Operations applied: {self.applied_count}."
            )

    def _active_panel_buttons(self):
        """Return the list of buttons currently visible in the left control panel."""
        buttons = list(self.mode_buttons.values())
        if self.mode == self.MODE_PRIMITIVES:
            buttons.extend(self.primitive_tool_buttons.values())
            if self.primitive_tool == self.PRIMITIVE_LINE:
                buttons.append(self.line_sample_btn)
            elif self.primitive_tool == self.PRIMITIVE_CIRCLE:
                buttons.extend(self.circle_adjust_buttons)
            else:
                buttons.extend(self.ellipse_adjust_buttons)
            buttons.append(self.primitive_clear_btn)
        elif self.mode == self.MODE_CURVES:
            buttons.extend(self.curve_type_buttons.values())
            buttons.extend(self.curve_param_buttons)
            buttons.append(self.curve_clear_btn)
        else:
            buttons.extend(self.shape_buttons.values())
            buttons.extend(self.transform_buttons)
            buttons.append(self.transform_reset_btn)
        return buttons

    def handle_event(self, event):
        """Handle ESC navigation, button clicks, and canvas mouse interactions."""
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.state_manager.change_state(config.STATE_MAIN_MENU)
            return

        for button in self.nav_buttons + self._active_panel_buttons():
            if button.handle_event(event):
                return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.is_inside_canvas(*event.pos):
                cx, cy = self.screen_to_cartesian(*event.pos)
                self._handle_canvas_click(cx, cy)

    def _handle_canvas_click(self, cx, cy):
        """Process a left-click inside the canvas in Cartesian coordinates."""
        if self.mode == self.MODE_PRIMITIVES:
            if self.primitive_tool == self.PRIMITIVE_LINE:
                if self.line_pending_start is None:
                    self.line_pending_start = (cx, cy)
                else:
                    self.line_points = [self.line_pending_start, (cx, cy)]
                    self.line_pending_start = None
            elif self.primitive_tool == self.PRIMITIVE_CIRCLE:
                self.circle_center = (cx, cy)
                if self.circle_radius == 0:
                    self.circle_radius = 60
            elif self.primitive_tool == self.PRIMITIVE_ELLIPSE:
                self.ellipse_center = (cx, cy)
                if self.ellipse_rx == 0 and self.ellipse_ry == 0:
                    self.ellipse_rx = 100
                    self.ellipse_ry = 60
        elif self.mode == self.MODE_CURVES:
            required = 3 if self.curve_type == self.CURVE_QUADRATIC else 4
            if len(self.curve_control_points) >= required:
                self.curve_control_points = [(cx, cy)]
            else:
                self.curve_control_points.append((cx, cy))
        self._update_status_message()

    def update(self, dt):
        """Update button hover states and live Cartesian cursor readout."""
        mouse_pos = pygame.mouse.get_pos()
        for button in self.nav_buttons + self._active_panel_buttons():
            button.update(mouse_pos)

        if self.is_inside_canvas(*mouse_pos):
            self.hover_cartesian = self.screen_to_cartesian(*mouse_pos)
        else:
            self.hover_cartesian = None

    def _plot_pixel(self, surface, sx, sy, color):
        """Plot a single pixel if it lies strictly inside the canvas bounds."""
        if (
            self.canvas_rect.left <= sx < self.canvas_rect.right
            and self.canvas_rect.top <= sy < self.canvas_rect.bottom
        ):
            surface.set_at((sx, sy), color)

    def _plot_cartesian_pixels(self, surface, cartesian_points, color):
        """Convert Cartesian (x, y) coordinates to screen space and plot clipped pixels."""
        for cx, cy in cartesian_points:
            sx, sy = self.cartesian_to_screen(cx, cy)
            self._plot_pixel(surface, sx, sy, color)

    def _draw_polygon_bresenham(self, surface, vertices, color):
        """Draw a closed polygon outline using custom `bresenham_line()`."""
        if len(vertices) < 2:
            return
        for i in range(len(vertices)):
            x0, y0 = vertices[i]
            x1, y1 = vertices[(i + 1) % len(vertices)]
            pts = bresenham_line(round(x0), round(y0), round(x1), round(y1))
            self._plot_cartesian_pixels(surface, pts, color)

    def _draw_canvas_grid(self, surface):
        """Draw the coordinate canvas background, grid lines, and X/Y axes."""
        pygame.draw.rect(surface, config.BG_PANEL, self.canvas_rect, border_radius=10)

        ox, oy = self.canvas_rect.centerx, self.canvas_rect.centery
        for x in range(ox, self.canvas_rect.right, self.GRID_STEP):
            pygame.draw.line(
                surface, config.GRID_LINE, (x, self.canvas_rect.top), (x, self.canvas_rect.bottom), 1
            )
        for x in range(ox - self.GRID_STEP, self.canvas_rect.left, -self.GRID_STEP):
            pygame.draw.line(
                surface, config.GRID_LINE, (x, self.canvas_rect.top), (x, self.canvas_rect.bottom), 1
            )
        for y in range(oy, self.canvas_rect.bottom, self.GRID_STEP):
            pygame.draw.line(
                surface, config.GRID_LINE, (self.canvas_rect.left, y), (self.canvas_rect.right, y), 1
            )
        for y in range(oy - self.GRID_STEP, self.canvas_rect.top, -self.GRID_STEP):
            pygame.draw.line(
                surface, config.GRID_LINE, (self.canvas_rect.left, y), (self.canvas_rect.right, y), 1
            )

        # Primary Cartesian axes
        axis_color = (95, 115, 165)
        pygame.draw.line(
            surface, axis_color, (self.canvas_rect.left, oy), (self.canvas_rect.right, oy), 2
        )
        pygame.draw.line(
            surface, axis_color, (ox, self.canvas_rect.top), (ox, self.canvas_rect.bottom), 2
        )

        # Axis labels
        surface.blit(
            self.small_font.render("+X", True, config.TEXT_MUTED),
            (self.canvas_rect.right - 26, oy + 6),
        )
        surface.blit(
            self.small_font.render("+Y", True, config.TEXT_MUTED),
            (ox + 8, self.canvas_rect.top + 6),
        )
        surface.blit(
            self.small_font.render("(0,0)", True, config.TEXT_MUTED),
            (ox + 6, oy + 6),
        )

        pygame.draw.rect(
            surface, config.BUTTON_BORDER, self.canvas_rect, width=2, border_radius=10
        )

    def _draw_canvas_content(self, surface):
        """Render the active lab output inside the clipped canvas region."""
        previous_clip = surface.get_clip()
        surface.set_clip(self.canvas_rect)

        if self.mode == self.MODE_PRIMITIVES:
            self._draw_primitives_canvas(surface)
        elif self.mode == self.MODE_CURVES:
            self._draw_curves_canvas(surface)
        else:
            self._draw_transformations_canvas(surface)

        surface.set_clip(previous_clip)

    def _draw_primitives_canvas(self, surface):
        """Render Bresenham Line, Midpoint Circle, or Midpoint Ellipse pixels."""
        if self.primitive_tool == self.PRIMITIVE_LINE:
            if len(self.line_points) == 2:
                (x0, y0), (x1, y1) = self.line_points
                pixels = bresenham_line(x0, y0, x1, y1)
                self._plot_cartesian_pixels(surface, pixels, config.ACCENT_CYAN)
                for pt in self.line_points:
                    sx, sy = self.cartesian_to_screen(*pt)
                    pygame.draw.circle(surface, config.ACCENT_AMBER, (sx, sy), 5)
            if self.line_pending_start is not None:
                sx, sy = self.cartesian_to_screen(*self.line_pending_start)
                pygame.draw.circle(surface, config.ACCENT_AMBER, (sx, sy), 5)

        elif self.primitive_tool == self.PRIMITIVE_CIRCLE:
            cx, cy = self.circle_center
            pixels = midpoint_circle(cx, cy, self.circle_radius)
            self._plot_cartesian_pixels(surface, pixels, config.ACCENT_CYAN)
            sx, sy = self.cartesian_to_screen(cx, cy)
            pygame.draw.circle(surface, config.ACCENT_AMBER, (sx, sy), 4)

        elif self.primitive_tool == self.PRIMITIVE_ELLIPSE:
            cx, cy = self.ellipse_center
            pixels = midpoint_ellipse(cx, cy, self.ellipse_rx, self.ellipse_ry)
            self._plot_cartesian_pixels(surface, pixels, config.ACCENT_CYAN)
            sx, sy = self.cartesian_to_screen(cx, cy)
            pygame.draw.circle(surface, config.ACCENT_AMBER, (sx, sy), 4)

    def _draw_curves_canvas(self, surface):
        """Render control polygon, control points, and Bezier curve."""
        pts = self.curve_control_points
        # Draw control polygon using Bresenham lines
        for a, b in zip(pts, pts[1:]):
            poly_pixels = bresenham_line(round(a[0]), round(a[1]), round(b[0]), round(b[1]))
            self._plot_cartesian_pixels(surface, poly_pixels, (110, 125, 165))

        # Compute and render Bezier curve when enough control points exist
        curve_pts = []
        if self.curve_type == self.CURVE_QUADRATIC and len(pts) == 3:
            curve_pts = quadratic_bezier(pts[0], pts[1], pts[2], steps=self.curve_steps)
        elif self.curve_type == self.CURVE_CUBIC and len(pts) == 4:
            curve_pts = cubic_bezier(
                pts[0], pts[1], pts[2], pts[3], steps=self.curve_steps
            )

        for a, b in zip(curve_pts, curve_pts[1:]):
            seg_pixels = bresenham_line(round(a[0]), round(a[1]), round(b[0]), round(b[1]))
            self._plot_cartesian_pixels(surface, seg_pixels, config.ACCENT_AMBER)

        for idx, pt in enumerate(pts):
            sx, sy = self.cartesian_to_screen(*pt)
            pygame.draw.circle(surface, config.ACCENT_CYAN, (sx, sy), 6)
            label = self.small_font.render(f"P{idx}", True, config.TEXT_WHITE)
            surface.blit(label, (sx + 8, sy - 8))

    def _draw_transformations_canvas(self, surface):
        """Render original and transformed shapes in Cartesian space."""
        original = self._get_base_shape_points()
        transformed = transform_points(original, self.current_matrix)

        self._draw_polygon_bresenham(surface, original, config.ACCENT_CYAN)
        self._draw_polygon_bresenham(surface, transformed, config.ACCENT_AMBER)

    def _draw_control_panel(self, surface):
        """Draw the left control panel background, active labels, and buttons."""
        pygame.draw.rect(
            surface, config.BG_PANEL, self.control_panel_rect, border_radius=10
        )
        pygame.draw.rect(
            surface, config.BUTTON_BORDER, self.control_panel_rect, width=2, border_radius=10
        )

        if self.mode == self.MODE_PRIMITIVES:
            self._draw_primitives_info(surface)
        elif self.mode == self.MODE_CURVES:
            self._draw_curves_info(surface)
        else:
            self._draw_transformations_info(surface)

        for button in self._active_panel_buttons():
            button.draw(surface)

    def _draw_primitives_info(self, surface):
        """Render parameter readouts for the Primitives tab."""
        x = 34
        if self.primitive_tool == self.PRIMITIVE_LINE:
            surface.blit(
                self.section_font.render("Bresenham Line", True, config.TEXT_WHITE),
                (x, 184),
            )
            if len(self.line_points) == 2:
                p0, p1 = self.line_points
                surface.blit(
                    self.body_font.render(f"P0: {p0}", True, config.TEXT_MUTED),
                    (x, 214),
                )
                surface.blit(
                    self.body_font.render(f"P1: {p1}", True, config.TEXT_MUTED),
                    (x, 240),
                )
            else:
                surface.blit(
                    self.body_font.render("Click canvas for P0, P1", True, config.TEXT_MUTED),
                    (x, 214),
                )
        elif self.primitive_tool == self.PRIMITIVE_CIRCLE:
            surface.blit(
                self.section_font.render("Midpoint Circle", True, config.TEXT_WHITE),
                (x, 184),
            )
            surface.blit(
                self.body_font.render(
                    f"Center: {self.circle_center}   R: {self.circle_radius}",
                    True,
                    config.TEXT_MUTED,
                ),
                (x, 212),
            )
        else:
            surface.blit(
                self.section_font.render("Midpoint Ellipse", True, config.TEXT_WHITE),
                (x, 184),
            )
            surface.blit(
                self.body_font.render(
                    f"Center: {self.ellipse_center}   RX: {self.ellipse_rx}",
                    True,
                    config.TEXT_MUTED,
                ),
                (x, 208),
            )
            surface.blit(
                self.body_font.render(f"RY: {self.ellipse_ry}", True, config.TEXT_MUTED),
                (x, 272),
            )

    def _draw_curves_info(self, surface):
        """Render parameter readouts for the Bezier Curves tab."""
        x = 34
        surface.blit(
            self.section_font.render(
                f"Steps: {self.curve_steps}", True, config.TEXT_WHITE
            ),
            (x, 180),
        )
        y = 258
        for idx, pt in enumerate(self.curve_control_points):
            surface.blit(
                self.body_font.render(f"P{idx}: {pt}", True, config.TEXT_MUTED),
                (x, y),
            )
            y += 26

    def _draw_transformations_info(self, surface):
        """Render parameter readouts for the Transformations tab."""
        x = 34
        surface.blit(
            self.small_font.render(
                f"Translate (TX={self.tx}, TY={self.ty})", True, config.TEXT_WHITE
            ),
            (x, 176),
        )
        surface.blit(
            self.small_font.render(
                f"Scale (SX={self.sx:.2f}, SY={self.sy:.2f})", True, config.TEXT_WHITE
            ),
            (x, 240),
        )
        surface.blit(
            self.small_font.render(
                f"Rotate (Angle={self.angle_deg} deg)", True, config.TEXT_WHITE
            ),
            (x, 304),
        )
        surface.blit(
            self.small_font.render("Reflect across axis:", True, config.TEXT_WHITE),
            (x, 368),
        )
        surface.blit(
            self.small_font.render(
                "Cyan: Original   |   Amber: Transformed", True, config.TEXT_MUTED
            ),
            (x, 444),
        )
        surface.blit(
            self.small_font.render(
                f"Applied operations: {self.applied_count}", True, config.TEXT_MUTED
            ),
            (x, 468),
        )

    def draw(self, surface):
        """Render the complete Graphics Lab interface."""
        surface.fill(config.BG_DARK)

        # Header title and live cursor coordinates
        title_surf = self.title_font.render("GRAPHICS LAB", True, config.TEXT_WHITE)
        surface.blit(title_surf, (24, 18))

        coord_text = (
            f"Cursor: {self.hover_cartesian}"
            if self.hover_cartesian is not None
            else "Cursor: outside canvas"
        )
        coord_surf = self.body_font.render(coord_text, True, config.ACCENT_CYAN)
        surface.blit(coord_surf, (260, 26))

        for button in self.nav_buttons:
            button.draw(surface)

        self._draw_control_panel(surface)
        self._draw_canvas_grid(surface)
        self._draw_canvas_content(surface)

        # Bottom status bar
        pygame.draw.rect(surface, config.BG_PANEL, self.status_rect, border_radius=8)
        pygame.draw.rect(
            surface, config.BUTTON_BORDER, self.status_rect, width=1, border_radius=8
        )
        status_surf = self.body_font.render(self.status_message, True, config.TEXT_WHITE)
        status_text_rect = status_surf.get_rect(
            midleft=(self.status_rect.x + 16, self.status_rect.centery)
        )
        surface.blit(status_surf, status_text_rect)
