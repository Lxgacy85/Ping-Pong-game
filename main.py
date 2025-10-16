import pygame
from game.game_engine import GameEngine

# Initialize pygame/Start application
pygame.init()
# Initialize audio mixer (safe defaults)
try:
    if pygame.mixer.get_init() is None:
        pygame.mixer.init(frequency=44100, size=-16, channels=1)
except Exception:
    # If mixer fails (no audio device), continue without sound
    pass

# Screen dimensions
WIDTH, HEIGHT = 800, 600
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ping Pong - Pygame Version")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Clock
clock = pygame.time.Clock()
FPS = 60

# Game loop
engine = GameEngine(WIDTH, HEIGHT)

def main():
    running = True
    while running:
        SCREEN.fill(BLACK)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                # ESC quits anytime
                if event.key == pygame.K_ESCAPE:
                    running = False
                # If game over, allow choosing best-of 3/5/7 to restart
                elif engine.game_over:
                    if event.key in (pygame.K_3, pygame.K_KP3):
                        engine.reset_match(2)  # best of 3 -> first to 2
                    elif event.key in (pygame.K_5, pygame.K_KP5):
                        engine.reset_match(3)  # best of 5 -> first to 3
                    elif event.key in (pygame.K_7, pygame.K_KP7):
                        engine.reset_match(4)  # best of 7 -> first to 4

        engine.handle_input()
        engine.update()
        engine.render(SCREEN)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()
