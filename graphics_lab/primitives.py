"""Custom 2D raster graphics primitives (no Pygame drawing wrappers)."""


def _add_unique(point, points, seen):
    """Append an integer (x, y) point only if it has not been added yet."""
    if point not in seen:
        seen.add(point)
        points.append(point)


def _add_symmetric_8(cx, cy, x, y, points, seen):
    """Add all eight octant reflections of (x, y) around center (cx, cy)."""
    candidates = (
        (cx + x, cy + y),
        (cx - x, cy + y),
        (cx + x, cy - y),
        (cx - x, cy - y),
        (cx + y, cy + x),
        (cx - y, cy + x),
        (cx + y, cy - x),
        (cx - y, cy - x),
    )
    for pt in candidates:
        _add_unique(pt, points, seen)


def _add_symmetric_4(cx, cy, x, y, points, seen):
    """Add all four quadrant reflections of (x, y) around center (cx, cy)."""
    candidates = (
        (cx + x, cy + y),
        (cx - x, cy + y),
        (cx + x, cy - y),
        (cx - x, cy - y),
    )
    for pt in candidates:
        _add_unique(pt, points, seen)


def bresenham_line(x0, y0, x1, y1):
    """Generate integer (x, y) pixels for a line using Bresenham's algorithm.

    Supports all eight octants, positive/negative slopes, horizontal/vertical/
    diagonal lines, and reversed endpoints. Both endpoints are always included.
    """
    x, y = int(x0), int(y0)
    end_x, end_y = int(x1), int(y1)

    # Canonicalize direction so (A -> B) and (B -> A) produce identical pixels
    # even when the ideal line passes through exact half-pixel midpoints.
    reversed_order = (x, y) > (end_x, end_y)
    if reversed_order:
        x, y, end_x, end_y = end_x, end_y, x, y

    dx = abs(end_x - x)
    dy = -abs(end_y - y)
    sx = 1 if x < end_x else -1
    sy = 1 if y < end_y else -1
    err = dx + dy

    points = []
    while True:
        points.append((x, y))
        if x == end_x and y == end_y:
            break

        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy

    if reversed_order:
        points.reverse()
    return points


def midpoint_circle(cx, cy, radius):
    """Generate unique integer (x, y) pixels for a circle via Midpoint Circle.

    Uses eight-way symmetry around (cx, cy). Handles radius == 0 as a single
    point and rejects negative radii.
    """
    cx, cy, radius = int(cx), int(cy), int(radius)
    if radius < 0:
        raise ValueError("radius must be non-negative")
    if radius == 0:
        return [(cx, cy)]

    points = []
    seen = set()

    x = 0
    y = radius
    p = 1 - radius

    while x <= y:
        _add_symmetric_8(cx, cy, x, y, points, seen)
        x += 1
        if p < 0:
            p += 2 * x + 1
        else:
            y -= 1
            p += 2 * (x - y) + 1

    return points


def midpoint_ellipse(cx, cy, rx, ry):
    """Generate unique integer (x, y) pixels for an ellipse via Midpoint Ellipse.

    Uses two decision regions (Region 1: |slope| < 1, Region 2: |slope| >= 1)
    and four-way symmetry around (cx, cy). Handles zero radii as a point or
    axis-aligned line and rejects negative radii.
    """
    cx, cy, rx, ry = int(cx), int(cy), int(rx), int(ry)
    if rx < 0 or ry < 0:
        raise ValueError("rx and ry must be non-negative")
    if rx == 0 and ry == 0:
        return [(cx, cy)]
    if rx == 0:
        return [(cx, y) for y in range(cy - ry, cy + ry + 1)]
    if ry == 0:
        return [(x, cy) for x in range(cx - rx, cx + rx + 1)]

    points = []
    seen = set()

    rx2 = rx * rx
    ry2 = ry * ry
    two_rx2 = 2 * rx2
    two_ry2 = 2 * ry2

    x = 0
    y = ry
    px = 0
    py = two_rx2 * y

    # Region 1: step along x while slope magnitude < 1
    p1 = ry2 - (rx2 * ry) + (0.25 * rx2)
    while px < py:
        _add_symmetric_4(cx, cy, x, y, points, seen)
        x += 1
        px += two_ry2
        if p1 < 0:
            p1 += ry2 + px
        else:
            y -= 1
            py -= two_rx2
            p1 += ry2 + px - py

    # Region 2: step along y from the transition point down to y == 0
    p2 = ry2 * (x + 0.5) ** 2 + rx2 * (y - 1) ** 2 - rx2 * ry2
    while y >= 0:
        _add_symmetric_4(cx, cy, x, y, points, seen)
        y -= 1
        py -= two_rx2
        if p2 > 0:
            p2 += rx2 - py
        else:
            x += 1
            px += two_ry2
            p2 += rx2 - py + px

    return points
