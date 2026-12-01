"""Custom 2D homogeneous coordinate transformations (independent of Pygame)."""

import math


def _validate_number(value, name="value"):
    """Validate that `value` is a finite real number (rejecting booleans)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a real number, got {type(value).__name__}")
    numeric = float(value)
    if not math.isfinite(numeric):
        raise ValueError(f"{name} must be finite, got {value!r}")
    return numeric


def _validate_point(point, name="point"):
    """Validate that `point` is a 2-element (x, y) sequence of finite numbers."""
    if not isinstance(point, (tuple, list)) or len(point) != 2:
        raise ValueError(f"{name} must be a (x, y) tuple or list of length 2")
    x = _validate_number(point[0], f"{name}[0]")
    y = _validate_number(point[1], f"{name}[1]")
    return x, y


def _validate_matrix(matrix):
    """Validate that `matrix` is a 3x3 sequence of finite numbers."""
    if not isinstance(matrix, (tuple, list)) or len(matrix) != 3:
        raise ValueError("transformation_matrix must be a 3x3 matrix")
    validated = []
    for r_idx, row in enumerate(matrix):
        if not isinstance(row, (tuple, list)) or len(row) != 3:
            raise ValueError("transformation_matrix must be a 3x3 matrix")
        validated.append(
            [_validate_number(val, f"matrix[{r_idx}][{c_idx}]") for c_idx, val in enumerate(row)]
        )
    return validated


def multiply_matrices(m1, m2):
    """Multiply two 3x3 homogeneous transformation matrices (m1 @ m2)."""
    a = _validate_matrix(m1)
    b = _validate_matrix(m2)
    return [
        [
            a[row][0] * b[0][col] + a[row][1] * b[1][col] + a[row][2] * b[2][col]
            for col in range(3)
        ]
        for row in range(3)
    ]


def translation_matrix(tx, ty):
    """Return a 3x3 homogeneous translation matrix for offsets (tx, ty)."""
    tx_f = _validate_number(tx, "tx")
    ty_f = _validate_number(ty, "ty")
    return [
        [1.0, 0.0, tx_f],
        [0.0, 1.0, ty_f],
        [0.0, 0.0, 1.0],
    ]


def scaling_matrix(sx, sy, origin=(0, 0)):
    """Return a 3x3 scaling matrix for factors (sx, sy) about `origin`."""
    sx_f = _validate_number(sx, "sx")
    sy_f = _validate_number(sy, "sy")
    ox, oy = _validate_point(origin, "origin")

    # T(ox, oy) @ S(sx, sy) @ T(-ox, -oy)
    return [
        [sx_f, 0.0, ox * (1.0 - sx_f)],
        [0.0, sy_f, oy * (1.0 - sy_f)],
        [0.0, 0.0, 1.0],
    ]


def rotation_matrix(angle_degrees, origin=(0, 0)):
    """Return a 3x3 counter-clockwise rotation matrix around `origin`."""
    angle_f = _validate_number(angle_degrees, "angle_degrees")
    ox, oy = _validate_point(origin, "origin")

    theta = math.radians(angle_f)
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)

    # T(ox, oy) @ R(theta) @ T(-ox, -oy)
    return [
        [cos_t, -sin_t, ox - ox * cos_t + oy * sin_t],
        [sin_t, cos_t, oy - ox * sin_t - oy * cos_t],
        [0.0, 0.0, 1.0],
    ]


def reflection_matrix(axis="x"):
    """Return a 3x3 reflection matrix across 'x', 'y', or 'origin'."""
    if not isinstance(axis, str):
        raise ValueError("axis must be a string ('x', 'y', or 'origin')")

    normalized = axis.strip().lower()
    if normalized == "x":
        return [
            [1.0, 0.0, 0.0],
            [0.0, -1.0, 0.0],
            [0.0, 0.0, 1.0],
        ]
    if normalized == "y":
        return [
            [-1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 1.0],
        ]
    if normalized == "origin":
        return [
            [-1.0, 0.0, 0.0],
            [0.0, -1.0, 0.0],
            [0.0, 0.0, 1.0],
        ]
    raise ValueError(f"Unsupported reflection axis: {axis!r}. Use 'x', 'y', or 'origin'.")


def _apply_validated_matrix(point, matrix):
    """Apply a pre-validated 3x3 matrix to a point using column-vector [x, y, 1]^T."""
    x, y = _validate_point(point)
    nx = matrix[0][0] * x + matrix[0][1] * y + matrix[0][2]
    ny = matrix[1][0] * x + matrix[1][1] * y + matrix[1][2]
    w = matrix[2][0] * x + matrix[2][1] * y + matrix[2][2]
    if w == 0.0:
        raise ValueError("Homogeneous coordinate w became zero during transformation")
    return (nx / w, ny / w)


def transform_points(points, transformation_matrix):
    """Apply a 3x3 homogeneous transformation matrix to a collection of points."""
    matrix = _validate_matrix(transformation_matrix)
    return [_apply_validated_matrix(pt, matrix) for pt in points]


def translate_point(point, tx, ty):
    """Translate a 2D point by (tx, ty): x' = x + tx, y' = y + ty."""
    x, y = _validate_point(point)
    tx_f = _validate_number(tx, "tx")
    ty_f = _validate_number(ty, "ty")
    return (x + tx_f, y + ty_f)


def scale_point(point, sx, sy, origin=(0, 0)):
    """Scale a 2D point by (sx, sy) relative to `origin`."""
    x, y = _validate_point(point)
    sx_f = _validate_number(sx, "sx")
    sy_f = _validate_number(sy, "sy")
    ox, oy = _validate_point(origin, "origin")
    return (ox + sx_f * (x - ox), oy + sy_f * (y - oy))


def rotate_point(point, angle_degrees, origin=(0, 0)):
    """Rotate a 2D point by `angle_degrees` around `origin`."""
    x, y = _validate_point(point)
    angle_f = _validate_number(angle_degrees, "angle_degrees")
    ox, oy = _validate_point(origin, "origin")

    theta = math.radians(angle_f)
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)
    dx = x - ox
    dy = y - oy
    return (ox + dx * cos_t - dy * sin_t, oy + dx * sin_t + dy * cos_t)


def reflect_point(point, axis="x"):
    """Reflect a 2D point across the X-axis, Y-axis, or origin."""
    matrix = reflection_matrix(axis)
    return _apply_validated_matrix(point, matrix)
