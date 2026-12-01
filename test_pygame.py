
import pygame

# Initialize Pygame
pygame.init()

# Create window
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Speed Rush - Graphics Test")

# Colors
BACKGROUND = (25, 25, 35)
RED = (220, 40, 40)
WHITE = (255, 255, 255)

clock = pygame.time.Clock()
running = True

# Main Game Loop
while running:

    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Clear screen
    screen.fill(BACKGROUND)

    # Draw rectangle
    pygame.draw.rect(
        screen, RED, (350, 250, 100, 150)
    )

    # Draw circle
    pygame.draw.circle(
        screen, WHITE, (400, 300), 25
    )

    # Update display
    pygame.display.flip()

    # Limit FPS
    clock.tick(60)

pygame.quit()
