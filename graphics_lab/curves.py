"""Custom Quadratic and Cubic Bezier curve generators."""


def _validate_steps(steps):
    """Ensure `steps` is a positive integer (rejecting booleans and <= 0)."""
    if isinstance(steps, bool) or not isinstance(steps, int) or steps <= 0:
        raise ValueError("steps must be a positive integer")


def quadratic_bezier(p0, p1, p2, steps=100):
    """Sample a Quadratic Bezier curve from p0 to p2 using control point p1.

    Formula:
        B(t) = (1 - t)^2 * P0 + 2 * (1 - t) * t * P1 + t^2 * P2,  t in [0, 1]

    Args:
        p0: Start point (x, y).
        p1: Control point (x, y).
        p2: End point (x, y).
        steps: Positive integer number of uniform intervals (returns steps + 1 points).

    Returns:
        List of (x, y) floating-point coordinates from p0 to p2.
    """
    _validate_steps(steps)

    x0, y0 = float(p0[0]), float(p0[1])
    x1, y1 = float(p1[0]), float(p1[1])
    x2, y2 = float(p2[0]), float(p2[1])

    points = []
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t

        b0 = u * u
        b1 = 2.0 * u * t
        b2 = t * t

        x = b0 * x0 + b1 * x1 + b2 * x2
        y = b0 * y0 + b1 * y1 + b2 * y2
        points.append((x, y))

    return points


def cubic_bezier(p0, p1, p2, p3, steps=100):
    """Sample a Cubic Bezier curve from p0 to p3 using control points p1, p2.

    Formula:
        B(t) = (1 - t)^3 * P0 + 3 * (1 - t)^2 * t * P1
             + 3 * (1 - t) * t^2 * P2 + t^3 * P3,  t in [0, 1]

    Args:
        p0: Start point (x, y).
        p1: First control point (x, y).
        p2: Second control point (x, y).
        p3: End point (x, y).
        steps: Positive integer number of uniform intervals (returns steps + 1 points).

    Returns:
        List of (x, y) floating-point coordinates from p0 to p3.
    """
    _validate_steps(steps)

    x0, y0 = float(p0[0]), float(p0[1])
    x1, y1 = float(p1[0]), float(p1[1])
    x2, y2 = float(p2[0]), float(p2[1])
    x3, y3 = float(p3[0]), float(p3[1])

    points = []
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        u2 = u * u
        t2 = t * t

        b0 = u2 * u
        b1 = 3.0 * u2 * t
        b2 = 3.0 * u * t2
        b3 = t2 * t

        x = b0 * x0 + b1 * x1 + b2 * x2 + b3 * x3
        y = b0 * y0 + b1 * y1 + b2 * y2 + b3 * y3
        points.append((x, y))

    return points
