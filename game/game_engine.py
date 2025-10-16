import pygame
import numpy as np
from .paddle import Paddle
from .ball import Ball
# Game Engine

WHITE = (255, 255, 255)

class GameEngine:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.screen_rect = pygame.Rect(0, 0, width, height)
        self.paddle_width = 10
        self.paddle_height = 100

        self.player = Paddle(10, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ai = Paddle(width - 20, height // 2 - 50, self.paddle_width, self.paddle_height)
        # Center the ball roughly in the middle
        self.ball = Ball(width // 2 - 6, height // 2 - 6, 12, 12, 7)

        self.player_score = 0
        self.ai_score = 0
        self.font = pygame.font.SysFont("Arial", 30)
        # Win condition
        self.winning_score = 3
        self.game_over = False
        self.winner_text = ""

        # Sounds
        self._init_sounds()

    def _init_sounds(self):
        """Initialize basic synthesized sound effects for paddle, wall, and score."""
        try:
            # Query mixer config; if mixer isn't initialized yet, use safe defaults
            init = pygame.mixer.get_init()
            if init is None:
                # Fallback defaults commonly supported
                freq, size, channels = 44100, -16, 1
            else:
                freq, size, channels = init

            def tone(frequency: float, duration_ms: int, volume: float = 0.4):
                samples = int(freq * (duration_ms / 1000.0))
                t = np.linspace(0, duration_ms / 1000.0, samples, False)
                # Simple sine wave; use float then scale to int16
                wave = np.sin(2 * np.pi * frequency * t) * volume
                # 16-bit signed
                audio = (wave * np.iinfo(np.int16).max).astype(np.int16)
                if channels == 2:
                    audio = np.column_stack((audio, audio))
                return pygame.sndarray.make_sound(audio)

            # Define simple cues
            self.snd_paddle = tone(800, 50, 0.35)
            self.snd_wall = tone(600, 50, 0.35)
            self.snd_score = tone(300, 200, 0.45)
        except Exception:
            # Failsafe: disable sounds if mixer/np not available
            self.snd_paddle = None
            self.snd_wall = None
            self.snd_score = None

    def _play_paddle(self):
        if self.snd_paddle:
            self.snd_paddle.play()

    def _play_wall(self):
        if self.snd_wall:
            self.snd_wall.play()

    def _play_score(self):
        if self.snd_score:
            self.snd_score.play()

    def reset_match(self, winning_score: int | None = None):
        """Reset scores and state; optionally set a new winning score."""
        if winning_score is not None:
            self.winning_score = int(winning_score)
        self.player_score = 0
        self.ai_score = 0
        self.game_over = False
        self.winner_text = ""
        # reset ball to center
        self.ball.reset(self.width // 2 - self.ball.width // 2, self.height // 2 - self.ball.height // 2)

    def handle_input(self):
        if self.game_over:
            return
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            self.player.move(-10, self.height)
        if keys[pygame.K_s]:
            self.player.move(10, self.height)

    def update(self):
        if not self.game_over:
            # Update ball with collisions against paddles and walls
            self.ball.update(
                paddles=[self.player, self.ai],
                screen_rect=self.screen_rect,
                on_paddle_hit=self._play_paddle,
                on_wall_hit=self._play_wall,
            )

        # Scoring: ball goes off left/right screen
        if not self.game_over:
            if self.ball.rect.left <= 0:
                self.ai_score += 1
                self.ball.reset(self.width // 2 - self.ball.width // 2, self.height // 2 - self.ball.height // 2)
                self._play_score()
            elif self.ball.rect.right >= self.width:
                self.player_score += 1
                self.ball.reset(self.width // 2 - self.ball.width // 2, self.height // 2 - self.ball.height // 2)
                self._play_score()

        # Check for win condition
        if not self.game_over:
            if self.player_score >= self.winning_score:
                self.game_over = True
                self.winner_text = "Player Wins!"
            elif self.ai_score >= self.winning_score:
                self.game_over = True
                self.winner_text = "AI Wins!"
            if self.game_over:
                # Freeze ball
                self.ball.velocity_x = 0
                self.ball.velocity_y = 0

        # Simple AI follows the ball
        if not self.game_over:
            self.ai.auto_track(self.ball, self.height)

    def render(self, screen):
        # Draw paddles and ball
        pygame.draw.rect(screen, WHITE, self.player.rect)
        pygame.draw.rect(screen, WHITE, self.ai.rect)
        pygame.draw.ellipse(screen, WHITE, self.ball.rect)
        pygame.draw.aaline(screen, WHITE, (self.width//2, 0), (self.width//2, self.height))

        # Draw score
        player_text = self.font.render(str(self.player_score), True, WHITE)
        ai_text = self.font.render(str(self.ai_score), True, WHITE)
        screen.blit(player_text, (self.width//4, 20))
        screen.blit(ai_text, (self.width * 3//4, 20))

        # Game over overlay
        if self.game_over:
            font_large = pygame.font.SysFont("Arial", 48)
            font_small = pygame.font.SysFont("Arial", 24)
            self.show_game_over(screen, self.winner_text, font_large, font_small)

    def draw_centered_text(self, screen, text, font, y, color=(255, 255, 255)):
        surf = font.render(text, True, color)
        rect = surf.get_rect(center=(screen.get_width() // 2, y))
        screen.blit(surf, rect)

    def show_game_over(self, screen, winner_text, font_large, font_small):
        overlay = pygame.Surface(screen.get_size(), flags=pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))  # translucent dark
        screen.blit(overlay, (0, 0))
        self.draw_centered_text(screen, winner_text, font_large, screen.get_height() // 2 - 40)
        self.draw_centered_text(screen, "Press 3 / 5 / 7 to Replay or ESC to Quit", font_small, screen.get_height() // 2 + 40)
        pygame.display.flip()

