"""Collision detection helpers for Speed Rush."""


def check_rect_collision(rect_a, rect_b):
    """Return True if two Pygame rectangles overlap."""
    return rect_a.colliderect(rect_b)


def find_colliding_enemy(player, enemies):
    """Return the first enemy whose rect collides with the player, or None."""
    for enemy in enemies:
        if check_rect_collision(player.rect, enemy.rect):
            return enemy
    return None


def has_collision(player, enemies):
    """Return True if the player collides with any active enemy."""
    return find_colliding_enemy(player, enemies) is not None
